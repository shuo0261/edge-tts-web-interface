import asyncio
import json
import logging
import os
import platform
import re
import shlex
import subprocess
import sys
import tempfile
import threading
import time
import uuid
import wave
from collections import defaultdict, deque

import edge_tts
import requests
from flask import Flask, Response, jsonify, render_template, request, send_from_directory, url_for
from werkzeug.utils import secure_filename

try:
    from vosk import KaldiRecognizer, Model as VoskModel, SetLogLevel as VoskSetLogLevel
    VoskSetLogLevel(-1)
except ImportError:
    KaldiRecognizer = None
    VoskModel = None

app = Flask(__name__)

# ==============================================================================
# Configuration (2H2G low-resource friendly defaults, override via env vars)
# ==============================================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app.config["TTS_FOLDER"] = os.path.join(BASE_DIR, "tts")
app.config["SAMPLES_FOLDER"] = os.path.join(BASE_DIR, "tts", "samples")
app.config["UPLOAD_FOLDER"] = os.path.join(BASE_DIR, "uploads")

MAX_TTS_CHARS = int(os.environ.get("MAX_TTS_CHARS", "3000"))
MAX_UPLOAD_MB = int(os.environ.get("MAX_UPLOAD_MB", "10"))
MAX_STT_SECONDS = int(os.environ.get("MAX_STT_SECONDS", "300"))
MAX_SCRIPT_SEGMENTS = int(os.environ.get("MAX_SCRIPT_SEGMENTS", "30"))
FILE_TTL_SECONDS = int(os.environ.get("FILE_TTL_SECONDS", "1800"))
RATE_LIMIT_PER_MIN = int(os.environ.get("RATE_LIMIT_PER_MIN", "20"))
STT_MAX_CONCURRENCY = max(1, int(os.environ.get("STT_MAX_CONCURRENCY", "1")))
TTS_MAX_CONCURRENCY = max(1, int(os.environ.get("TTS_MAX_CONCURRENCY", "4")))
API_TOKEN = os.environ.get("API_TOKEN", "").strip()
VOSK_MODEL_PATH = os.environ.get("VOSK_MODEL_PATH", os.path.join(BASE_DIR, "vosk-model-small-cn-0.22"))
VOICES_CACHE_FILE = os.path.join(BASE_DIR, "voices_cache.json")
VOICES_CACHE_TTL = 86400  # 24 hours

app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_MB * 1024 * 1024

os.makedirs(app.config["TTS_FOLDER"], exist_ok=True)
os.makedirs(app.config["SAMPLES_FOLDER"], exist_ok=True)
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

FFMPEG_BIN_DIR = os.path.abspath(os.path.join(BASE_DIR, "ffmpeg", "ffmpeg-master-latest-win64-gpl", "bin"))
FFMPEG_EXE = os.path.join(FFMPEG_BIN_DIR, "ffmpeg.exe")
FFPROBE_EXE = os.path.join(FFMPEG_BIN_DIR, "ffprobe.exe")

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

DEFAULT_FILE_NAME = "test"
DEFAULT_VOICE = "xiaoxiao"
SUPPORTED_OUTPUT_FORMATS = ("mp3", "wav")
SUPPORTED_STT_EXTENSIONS = (".wav", ".mp3", ".m4a", ".ogg", ".webm", ".flac")

# Built-in curated voice mapping (also acts as offline fallback)
voiceMap = {
    "xiaoxiao": "zh-CN-XiaoxiaoNeural",
    "xiaoyi": "zh-CN-XiaoyiNeural",
    "yunjian": "zh-CN-YunjianNeural",
    "yunxi": "zh-CN-YunxiNeural",
    "yunxia": "zh-CN-YunxiaNeural",
    "yunyang": "zh-CN-YunyangNeural",
    "xiaobei": "zh-CN-liaoning-XiaobeiNeural",
    "xiaoni": "zh-CN-shaanxi-XiaoniNeural",
    "hiugaai": "zh-HK-HiuGaaiNeural",
    "hiumaan": "zh-HK-HiuMaanNeural",
    "wanlung": "zh-HK-WanLungNeural",
    "hsiaochen": "zh-TW-HsiaoChenNeural",
    "hsioayu": "zh-TW-HsiaoYuNeural",
    "yunjhe": "zh-TW-YunJheNeural",
    "amy": "en-US-AriaNeural",
    "nanami": "ja-JP-NanamiNeural",
    "luna": "es-ES-ElviraNeural",
}

voiceChoices = {
    "xiaoxiao": {"zh": "晓晓（中国大陆 · 女）", "en": "Xiaoxiao (Mainland China · F)"},
    "xiaoyi": {"zh": "晓伊（中国大陆 · 女）", "en": "Xiaoyi (Mainland China · F)"},
    "yunjian": {"zh": "云健（中国大陆 · 男）", "en": "Yunjian (Mainland China · M)"},
    "yunxi": {"zh": "云希（中国大陆 · 男）", "en": "Yunxi (Mainland China · M)"},
    "yunxia": {"zh": "云夏（中国大陆 · 男）", "en": "Yunxia (Mainland China · M)"},
    "yunyang": {"zh": "云扬（中国大陆 · 男）", "en": "Yunyang (Mainland China · M)"},
    "xiaobei": {"zh": "晓北（辽宁方言 · 女）", "en": "Xiaobei (Liaoning · F)"},
    "xiaoni": {"zh": "晓妮（陕西方言 · 女）", "en": "Xiaoni (Shaanxi · F)"},
    "hiugaai": {"zh": "晓佳（中国香港 · 女）", "en": "HiuGaai (Hong Kong · F)"},
    "hiumaan": {"zh": "晓曼（中国香港 · 女）", "en": "HiuMaan (Hong Kong · F)"},
    "wanlung": {"zh": "云龙（中国香港 · 男）", "en": "WanLung (Hong Kong · M)"},
    "hsiaochen": {"zh": "晓臻（中国台湾 · 女）", "en": "HsiaoChen (Taiwan · F)"},
    "hsioayu": {"zh": "晓雨（中国台湾 · 女）", "en": "HsiaoYu (Taiwan · F)"},
    "yunjhe": {"zh": "云哲（中国台湾 · 男）", "en": "YunJhe (Taiwan · M)"},
    "amy": {"zh": "Aria（美国英语 · 女）", "en": "Aria (US English · F)"},
    "nanami": {"zh": "Nanami（日语 · 女）", "en": "Nanami (Japanese · F)"},
    "luna": {"zh": "Elvira（西班牙语 · 女）", "en": "Elvira (Spanish · F)"},
}

# Chinese short-name aliases for multi-speaker script mode: e.g. [晓晓] 你好
CHINESE_VOICE_ALIASES = {
    "晓晓": "zh-CN-XiaoxiaoNeural",
    "晓伊": "zh-CN-XiaoyiNeural",
    "云健": "zh-CN-YunjianNeural",
    "云希": "zh-CN-YunxiNeural",
    "云夏": "zh-CN-YunxiaNeural",
    "云扬": "zh-CN-YunyangNeural",
    "晓北": "zh-CN-liaoning-XiaobeiNeural",
    "晓妮": "zh-CN-shaanxi-XiaoniNeural",
    "晓佳": "zh-HK-HiuGaaiNeural",
    "晓曼": "zh-HK-HiuMaanNeural",
    "云龙": "zh-HK-WanLungNeural",
    "晓臻": "zh-TW-HsiaoChenNeural",
    "晓雨": "zh-TW-HsiaoYuNeural",
    "云哲": "zh-TW-YunJheNeural",
}

# OpenAI /v1/audio/speech voice compatibility map
OPENAI_VOICE_MAP = {
    "alloy": "zh-CN-XiaoxiaoNeural",
    "echo": "zh-CN-YunxiNeural",
    "fable": "zh-CN-YunyangNeural",
    "onyx": "zh-CN-YunjianNeural",
    "nova": "zh-CN-XiaoyiNeural",
    "shimmer": "en-US-AriaNeural",
}

# ==============================================================================
# Concurrency, Rate Limiting & Singleton Caches (2H2G protection)
# ==============================================================================
_vosk_model = None
_vosk_model_lock = threading.Lock()
_stt_semaphore = threading.BoundedSemaphore(STT_MAX_CONCURRENCY)
_tts_semaphore = threading.BoundedSemaphore(TTS_MAX_CONCURRENCY)

_rate_limit_lock = threading.Lock()
_rate_limit_buckets = defaultdict(deque)

_voices_lock = threading.Lock()
_voices_cache = {"loaded_at": 0.0, "voices": []}
_valid_short_names = set(voiceMap.values())


def _get_client_ip():
    forwarded = request.headers.get("X-Forwarded-For", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.remote_addr or "unknown"


def check_rate_limit():
    """Lightweight in-memory per-IP sliding window rate limiter."""
    if RATE_LIMIT_PER_MIN <= 0:
        return True, 0
    ip = _get_client_ip()
    now = time.time()
    cutoff = now - 60.0
    with _rate_limit_lock:
        if len(_rate_limit_buckets) > 2000:
            stale_ips = [k for k, v in _rate_limit_buckets.items() if not v or v[-1] < cutoff]
            for k in stale_ips:
                del _rate_limit_buckets[k]
        bucket = _rate_limit_buckets[ip]
        while bucket and bucket[0] < cutoff:
            bucket.popleft()
        if len(bucket) >= RATE_LIMIT_PER_MIN:
            retry_after = max(1, int(60 - (now - bucket[0])))
            return False, retry_after
        bucket.append(now)
    return True, 0


def cleanup_expired_files():
    """Remove expired temporary audio/subtitle files to keep disk usage bounded on 2H2G."""
    now = time.time()
    removed = 0
    for folder in (app.config["TTS_FOLDER"], app.config["UPLOAD_FOLDER"]):
        if not os.path.isdir(folder):
            continue
        for entry in os.scandir(folder):
            if not entry.is_file():
                continue
            try:
                if now - entry.stat().st_mtime > FILE_TTL_SECONDS:
                    os.remove(entry.path)
                    removed += 1
            except OSError:
                pass
    if removed:
        logger.info("Cleaned up %d expired temporary file(s)", removed)


def _start_cleanup_worker():
    def _loop():
        while True:
            time.sleep(300)
            try:
                cleanup_expired_files()
            except Exception as exc:
                logger.warning("Cleanup worker error: %s", exc)

    t = threading.Thread(target=_loop, daemon=True, name="file-cleanup")
    t.start()


_start_cleanup_worker()


# ==============================================================================
# Helper Utilities
# ==============================================================================
def normalize_file_name(file_name, default_name=DEFAULT_FILE_NAME):
    raw = (file_name or "").strip()
    # Keep CJK / alphanumeric / _ / - safely for download display, fallback to secure_filename
    safe = secure_filename(raw)
    if safe:
        return safe[:60]
    cleaned = re.sub(r"[^\w\u4e00-\u9fff\-]", "", raw)[:40]
    return cleaned or default_name


def remove_html(text):
    return re.sub(r"<[^>]+>", "", text or "")


def parse_bool(value):
    if isinstance(value, bool):
        return value
    if value is None:
        return False
    return str(value).strip().lower() in ("1", "true", "yes", "on")


def get_ffmpeg_command():
    return FFMPEG_EXE if os.path.exists(FFMPEG_EXE) else "ffmpeg"


def get_ffprobe_command():
    return FFPROBE_EXE if os.path.exists(FFPROBE_EXE) else "ffprobe"


def delete_file_if_exists(file_path):
    if file_path and os.path.exists(file_path):
        try:
            os.remove(file_path)
        except OSError:
            pass


def get_audio_duration(file_path):
    if not file_path or not os.path.exists(file_path) or os.path.getsize(file_path) < 256:
        return 0.0
    try:
        result = subprocess.run(
            [
                get_ffprobe_command(),
                "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                file_path,
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        return float((result.stdout or "0").strip() or 0)
    except Exception:
        return 0.0


def is_valid_audio_file(file_path):
    return get_audio_duration(file_path) > 0


def check_ffmpeg_installed():
    try:
        subprocess.run([get_ffmpeg_command(), "-version"], check=True, capture_output=True, text=True)
        logger.info("FFmpeg 已安装")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        logger.warning("FFmpeg 未安装")
        return False


def install_ffmpeg():
    system = platform.system().lower()
    logger.info("检测到操作系统: %s", system)
    if system == "linux":
        try:
            if subprocess.call(["apt-get", "--version"], stdout=subprocess.PIPE, stderr=subprocess.PIPE) == 0:
                subprocess.run(["sudo", "apt-get", "update"], check=True)
                subprocess.run(["sudo", "apt-get", "install", "-y", "ffmpeg"], check=True)
                return True
            logger.error("不支持的 Linux 包管理器，请手动安装 FFmpeg")
            return False
        except subprocess.CalledProcessError as e:
            logger.error("FFmpeg 安装失败: %s", e)
            return False
    elif system == "darwin":
        try:
            subprocess.run(["brew", "install", "ffmpeg"], check=True)
            return True
        except subprocess.CalledProcessError as e:
            logger.error("FFmpeg 安装失败: %s", e)
            return False
    elif system == "windows":
        try:
            ffmpeg_url = "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip"
            ffmpeg_zip = os.path.join(BASE_DIR, "ffmpeg.zip")
            ffmpeg_dir = os.path.join(BASE_DIR, "ffmpeg")
            logger.info("正在下载 FFmpeg...")
            response = requests.get(ffmpeg_url, timeout=60)
            response.raise_for_status()
            with open(ffmpeg_zip, "wb") as f:
                f.write(response.content)
            import zipfile
            with zipfile.ZipFile(ffmpeg_zip, "r") as zip_ref:
                zip_ref.extractall(ffmpeg_dir)
            delete_file_if_exists(ffmpeg_zip)
            ffmpeg_path = os.path.abspath(os.path.join(ffmpeg_dir, "ffmpeg-master-latest-win64-gpl", "bin"))
            os.environ["PATH"] += os.pathsep + ffmpeg_path
            return True
        except Exception as e:
            logger.error("FFmpeg 安装失败: %s", e)
            return False
    return False


def ensure_ffmpeg():
    if not check_ffmpeg_installed():
        logger.info("正在尝试自动安装 FFmpeg...")
        if not install_ffmpeg():
            logger.error("FFmpeg 安装失败，请手动安装")
            sys.exit(1)


def validate_prosody_param(value, suffix, default_val):
    if not value:
        return default_val, None
    val = str(value).strip()
    pattern = r"^[+-]\d+" + re.escape(suffix) + r"$"
    if not re.match(pattern, val):
        return None, f"参数格式无效：{val}（示例：+10{suffix} 或 -10{suffix}）"
    return val, None


# ==============================================================================
# Dynamic Edge Voice Catalog (Cached in memory + disk)
# ==============================================================================
def _fallback_voices_list():
    items = []
    for vid, short_name in voiceMap.items():
        parts = short_name.split("-")
        locale = "-".join(parts[:2]) if len(parts) >= 2 else "zh-CN"
        label = voiceChoices.get(vid, {"zh": short_name, "en": short_name})
        gender = "Male" if "男" in label["zh"] else "Female"
        items.append({
            "id": vid,
            "short_name": short_name,
            "locale": locale,
            "gender": gender,
            "label_zh": label["zh"],
            "label_en": label["en"],
            "featured": True,
        })
    return items


def _normalize_edge_voices(raw_voices):
    reverse_id = {v: k for k, v in voiceMap.items()}
    result = []
    for item in raw_voices:
        short_name = item.get("ShortName")
        if not short_name:
            continue
        locale = item.get("Locale", "")
        gender = item.get("Gender", "Female")
        vid = reverse_id.get(short_name)
        if vid and vid in voiceChoices:
            label_zh = voiceChoices[vid]["zh"]
            label_en = voiceChoices[vid]["en"]
            featured = True
        else:
            name_part = short_name.split("-")[-1].replace("Neural", "")
            gender_zh = "男" if gender == "Male" else "女"
            gender_en = "M" if gender == "Male" else "F"
            label_zh = f"{name_part} ({locale} · {gender_zh})"
            label_en = f"{name_part} ({locale} · {gender_en})"
            featured = False
        result.append({
            "id": vid or short_name,
            "short_name": short_name,
            "locale": locale,
            "gender": gender,
            "label_zh": label_zh,
            "label_en": label_en,
            "featured": featured,
        })
    # Put featured voices first, then Chinese, then English, then alphabetical
    def _sort_key(v):
        locale = v["locale"]
        prio = 0 if v["featured"] else (1 if locale.startswith("zh-") else (2 if locale.startswith("en-") else 3))
        return (prio, locale, v["short_name"])

    result.sort(key=_sort_key)
    return result


_voices_refreshing = False


def _refresh_voices_background():
    global _voices_refreshing
    try:
        raw_voices = asyncio.run(asyncio.wait_for(edge_tts.list_voices(), timeout=10))
        voices = _normalize_edge_voices(raw_voices)
        if voices:
            with _voices_lock:
                _voices_cache["voices"] = voices
                _voices_cache["loaded_at"] = time.time()
                _valid_short_names.update(v["short_name"] for v in voices)
            try:
                with open(VOICES_CACHE_FILE, "w", encoding="utf-8") as f:
                    json.dump(voices, f, ensure_ascii=False)
            except OSError:
                pass
            logger.info("Refreshed %d Edge voices in background", len(voices))
    except Exception as exc:
        logger.warning("Background Edge voice refresh failed (using fallback): %s", exc)
    finally:
        with _voices_lock:
            _voices_refreshing = False


def get_all_voices(force_refresh=False):
    global _voices_refreshing
    now = time.time()
    need_bg_refresh = False

    with _voices_lock:
        if not force_refresh and _voices_cache["voices"] and (now - _voices_cache["loaded_at"] < VOICES_CACHE_TTL):
            return _voices_cache["voices"]

        # Try disk cache first
        if not force_refresh and os.path.exists(VOICES_CACHE_FILE):
            try:
                if now - os.path.getmtime(VOICES_CACHE_FILE) < VOICES_CACHE_TTL:
                    with open(VOICES_CACHE_FILE, "r", encoding="utf-8") as f:
                        cached = json.load(f)
                    if isinstance(cached, list) and cached:
                        _voices_cache["voices"] = cached
                        _voices_cache["loaded_at"] = now
                        _valid_short_names.update(v["short_name"] for v in cached)
                        return cached
            except Exception as exc:
                logger.warning("Failed to read voices cache: %s", exc)

        # Return existing cache or built-in fallback immediately; refresh remote list in background
        if not _voices_cache["voices"]:
            _voices_cache["voices"] = _fallback_voices_list()
        if not _voices_refreshing:
            _voices_refreshing = True
            need_bg_refresh = True
        current_voices = _voices_cache["voices"]

    if need_bg_refresh:
        threading.Thread(target=_refresh_voices_background, daemon=True, name="voices-refresh").start()

    return current_voices


def resolve_voice(voice_input):
    """Resolve short ID, Chinese alias, OpenAI alias, or full Edge ShortName."""
    if not voice_input:
        return voiceMap[DEFAULT_VOICE]
    key = str(voice_input).strip()
    lower = key.lower()
    if lower in voiceMap:
        return voiceMap[lower]
    if key in CHINESE_VOICE_ALIASES:
        return CHINESE_VOICE_ALIASES[key]
    if lower in OPENAI_VOICE_MAP:
        return OPENAI_VOICE_MAP[lower]
    if key in _valid_short_names:
        return key
    # Allow standard Edge Neural ShortName format directly (e.g. en-US-JennyNeural)
    if re.match(r"^[a-z]{2,3}-[A-Z]{2}(?:-[a-z]+)?-[A-Za-z0-9]+Neural$", key):
        return key
    return None


# ==============================================================================
# Core TTS Engine (Direct Python async API + Multi-speaker / Pause Concat)
# ==============================================================================
def convert_audio_format(input_file, output_format, logs=None):
    output_file = os.path.splitext(input_file)[0] + f".{output_format}"
    command = [get_ffmpeg_command(), "-i", input_file, "-y", output_file]
    try:
        subprocess.run(command, check=True, capture_output=True, text=True)
        if is_valid_audio_file(output_file):
            return output_file
        if logs is not None:
            logs.append("[ERROR] 转换后的音频文件无效")
        delete_file_if_exists(output_file)
        return None
    except subprocess.CalledProcessError as e:
        if logs is not None:
            logs.append(f"[ERROR] FFmpeg 转换失败: {e.stderr or e}")
        return None


async def _synthesize_single_async(text, voice, rate, pitch, volume, mp3_path, srt_path=None):
    communicate = edge_tts.Communicate(
        text,
        voice,
        rate=rate,
        pitch=pitch,
        volume=volume,
    )
    submaker = edge_tts.SubMaker() if srt_path else None
    with open(mp3_path, "wb") as audio_f:
        async for chunk in communicate.stream():
            chunk_type = chunk.get("type")
            if chunk_type == "audio":
                audio_f.write(chunk["data"])
            elif submaker is not None and chunk_type in ("WordBoundary", "SentenceBoundary"):
                submaker.feed(chunk)

    if submaker is not None and srt_path:
        srt_text = submaker.get_srt()
        if srt_text:
            with open(srt_path, "w", encoding="utf-8") as srt_f:
                srt_f.write(srt_text)


def _parse_srt_time(ts):
    h, m, rest = ts.split(":")
    s, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0


def _format_srt_time(seconds):
    total_ms = max(0, int(round(seconds * 1000)))
    h = total_ms // 3600000
    total_ms %= 3600000
    m = total_ms // 60000
    total_ms %= 60000
    s = total_ms // 1000
    ms = total_ms % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _shift_srt_blocks(srt_text, offset_seconds, start_index):
    blocks = []
    idx = start_index
    for block in re.split(r"\r?\n\r?\n+", srt_text.strip()):
        lines = [ln for ln in block.splitlines() if ln.strip()]
        if len(lines) < 3 or "-->" not in lines[1]:
            continue
        start_str, end_str = [p.strip() for p in lines[1].split("-->")]
        new_start = _format_srt_time(_parse_srt_time(start_str) + offset_seconds)
        new_end = _format_srt_time(_parse_srt_time(end_str) + offset_seconds)
        content = "\n".join(lines[2:])
        blocks.append(f"{idx}\n{new_start} --> {new_end}\n{content}")
        idx += 1
    return blocks, idx


def _get_or_create_silence_mp3(duration_sec):
    ms = max(100, min(5000, int(round(duration_sec * 1000))))
    silence_path = os.path.join(app.config["SAMPLES_FOLDER"], f"silence_{ms}ms.mp3")
    if os.path.exists(silence_path) and os.path.getsize(silence_path) > 128:
        return silence_path
    cmd = [
        get_ffmpeg_command(),
        "-f", "lavfi",
        "-i", "anullsrc=r=24000:cl=mono",
        "-t", f"{ms / 1000.0:.3f}",
        "-q:a", "9",
        "-b:a", "48k",
        "-y",
        silence_path,
    ]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    return silence_path


# Matches [停顿1s], [停顿0.5s], [pause:1.5s], or [speaker] tags
SCRIPT_TAG_PATTERN = re.compile(r"\[(停顿|pause:?)\s*(\d+(?:\.\d+)?)s?\]", re.IGNORECASE)
SPEAKER_LINE_PATTERN = re.compile(r"^\s*\[([^\]]+)\]\s*(.+)$")


def parse_script_segments(text, default_voice):
    """
    Parse optional multi-speaker lines (`[晓晓] 你好`) and pause tags (`[停顿1s]` / `[pause:1s]`).
    Returns (is_script_mode, segments) where each segment is:
      ("speech", voice_short_name, text) or ("pause", duration_seconds, None)
    """
    has_pause = bool(SCRIPT_TAG_PATTERN.search(text))
    lines = text.splitlines()
    has_speaker = False
    for line in lines:
        m = SPEAKER_LINE_PATTERN.match(line)
        if m and resolve_voice(m.group(1)):
            has_speaker = True
            break

    if not has_pause and not has_speaker:
        return False, [("speech", default_voice, text)]

    segments = []
    current_voice = default_voice

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        m = SPEAKER_LINE_PATTERN.match(stripped)
        if m:
            maybe_voice = resolve_voice(m.group(1))
            if maybe_voice:
                current_voice = maybe_voice
                stripped = m.group(2).strip()

        # Split inline pause tags
        pos = 0
        for pm in SCRIPT_TAG_PATTERN.finditer(stripped):
            before = stripped[pos:pm.start()].strip()
            if before:
                segments.append(("speech", current_voice, before))
            dur = max(0.1, min(5.0, float(pm.group(2))))
            segments.append(("pause", dur, None))
            pos = pm.end()
        tail = stripped[pos:].strip()
        if tail:
            segments.append(("speech", current_voice, tail))

    return True, segments


def _concat_mp3_files(mp3_files, output_mp3):
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as lst:
        list_path = lst.name
        for fpath in mp3_files:
            escaped = os.path.abspath(fpath).replace("'", "'\\''")
            lst.write(f"file '{escaped}'\n")
    try:
        # Fast zero-CPU stream copy concat first
        cmd = [get_ffmpeg_command(), "-f", "concat", "-safe", "0", "-i", list_path, "-c", "copy", "-y", output_mp3]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0 or not is_valid_audio_file(output_mp3):
            # Fallback to lightweight re-encode if stream params differ
            cmd_re = [
                get_ffmpeg_command(), "-f", "concat", "-safe", "0", "-i", list_path,
                "-ar", "24000", "-ac", "1", "-b:a", "48k", "-y", output_mp3,
            ]
            subprocess.run(cmd_re, check=True, capture_output=True, text=True)
    finally:
        delete_file_if_exists(list_path)


def create_audio(text, voice_input, rate="+0%", pitch="+0Hz", volume="+0%", ssml=None, output_format="mp3",
                 generate_subtitles=False, file_name=DEFAULT_FILE_NAME):
    logs = []
    voice = resolve_voice(voice_input)
    if not voice:
        return "error", None, None, "无效的语音参数", ["[ERROR] 无效的语音参数"]

    clean_text = remove_html(ssml if ssml else text).strip()
    if not clean_text:
        return "error", None, None, "请输入要转换的文字", ["[ERROR] 文本为空"]
    if len(clean_text) > MAX_TTS_CHARS:
        msg = f"文本长度超出限制（当前 {len(clean_text)} 字，最大支持 {MAX_TTS_CHARS} 字）"
        return "error", None, None, msg, [f"[ERROR] {msg}"]

    is_script, segments = parse_script_segments(clean_text, voice)
    if len(segments) > MAX_SCRIPT_SEGMENTS:
        msg = f"剧本分段过多（当前 {len(segments)} 段，最大支持 {MAX_SCRIPT_SEGMENTS} 段）"
        return "error", None, None, msg, [f"[ERROR] {msg}"]

    job_id = uuid.uuid4().hex[:10]
    safe_base = normalize_file_name(file_name, DEFAULT_FILE_NAME)
    disk_stem = f"{safe_base}_{job_id}"
    temp_mp3 = os.path.join(app.config["TTS_FOLDER"], f"{disk_stem}.mp3")
    srt_path = os.path.join(app.config["TTS_FOLDER"], f"{disk_stem}.srt") if generate_subtitles else None

    if not _tts_semaphore.acquire(timeout=15):
        msg = "当前语音合成任务较多，请稍后重试"
        return "error", None, None, msg, [f"[WARN] {msg}"]

    part_files = []
    try:
        if not is_script:
            logs.append(f"[TTS] 音色: {voice} | 语速: {rate} | 音调: {pitch} | 音量: {volume} | 字数: {len(clean_text)}")
            asyncio.run(_synthesize_single_async(clean_text, voice, rate, pitch, volume, temp_mp3, srt_path))
        else:
            logs.append(f"[TTS] 剧本/停顿模式: 共 {len(segments)} 个片段")
            concat_inputs = []
            srt_blocks = []
            srt_index = 1
            elapsed = 0.0

            for i, (kind, val, seg_text) in enumerate(segments):
                if kind == "pause":
                    silence_mp3 = _get_or_create_silence_mp3(val)
                    concat_inputs.append(silence_mp3)
                    elapsed += get_audio_duration(silence_mp3) or val
                    logs.append(f"  - 片段 {i + 1}: 停顿 {val}s")
                else:
                    seg_mp3 = os.path.join(app.config["TTS_FOLDER"], f"{disk_stem}_p{i}.mp3")
                    seg_srt = os.path.join(app.config["TTS_FOLDER"], f"{disk_stem}_p{i}.srt") if srt_path else None
                    part_files.extend([seg_mp3, seg_srt])
                    asyncio.run(_synthesize_single_async(seg_text, val, rate, pitch, volume, seg_mp3, seg_srt))
                    seg_dur = get_audio_duration(seg_mp3)
                    if seg_dur <= 0:
                        continue
                    concat_inputs.append(seg_mp3)
                    logs.append(f"  - 片段 {i + 1}: [{val}] {seg_text[:20]}... ({seg_dur:.1f}s)")
                    if seg_srt and os.path.exists(seg_srt):
                        with open(seg_srt, "r", encoding="utf-8") as sf:
                            shifted, srt_index = _shift_srt_blocks(sf.read(), elapsed, srt_index)
                            srt_blocks.extend(shifted)
                    elapsed += seg_dur

            if not concat_inputs:
                return "error", None, None, "未生成有效语音片段", logs

            _concat_mp3_files(concat_inputs, temp_mp3)
            if srt_path and srt_blocks:
                with open(srt_path, "w", encoding="utf-8") as sf:
                    sf.write("\n\n".join(srt_blocks) + "\n")

        if not is_valid_audio_file(temp_mp3):
            delete_file_if_exists(temp_mp3)
            delete_file_if_exists(srt_path)
            logs.append("[ERROR] 语音文件生成失败，未得到有效音频")
            return "error", None, None, "语音文件生成失败，未得到有效音频", logs

        final_file = temp_mp3
        if output_format != "mp3":
            logs.append(f"[FFmpeg] 转换为 {output_format.upper()}...")
            final_file = convert_audio_format(temp_mp3, output_format, logs)
            delete_file_if_exists(temp_mp3)
            if not final_file:
                delete_file_if_exists(srt_path)
                return "error", None, None, "音频格式转换失败", logs

        dur = get_audio_duration(final_file)
        logs.append(f"[OK] 生成成功: {os.path.basename(final_file)} ({dur:.1f}s)")
        final_srt = srt_path if (srt_path and os.path.exists(srt_path)) else None
        return "success", final_file, final_srt, "", logs
    except Exception as e:
        delete_file_if_exists(temp_mp3)
        delete_file_if_exists(srt_path)
        logger.exception("TTS error")
        logs.append(f"[ERROR] 语音生成异常: {e}")
        return "error", None, None, f"语音生成失败：{e}", logs
    finally:
        _tts_semaphore.release()
        for pf in part_files:
            delete_file_if_exists(pf)


def process_tts_request(params):
    """Validate parameters and synthesize audio. Shared by web form and /api/tts."""
    text = params.get("text") or ""
    ssml = params.get("ssml") or ""
    voice = params.get("voice") or DEFAULT_VOICE
    output_format = (params.get("output_format") or "mp3").strip().lower()
    generate_subtitles = parse_bool(params.get("generate_subtitles"))
    file_name = normalize_file_name(params.get("file_name"), DEFAULT_FILE_NAME)

    if output_format not in SUPPORTED_OUTPUT_FORMATS:
        msg = f"不支持的输出格式：{output_format}（仅支持 {', '.join(SUPPORTED_OUTPUT_FORMATS)}）"
        return {"result": "error", "message": msg}, 400

    rate, err = validate_prosody_param(params.get("rate"), "%", "+0%")
    if err:
        return {"result": "error", "message": f"语速{err}"}, 400
    pitch, err = validate_prosody_param(params.get("pitch"), "Hz", "+0Hz")
    if err:
        return {"result": "error", "message": f"音调{err}"}, 400
    volume, err = validate_prosody_param(params.get("volume"), "%", "+0%")
    if err:
        return {"result": "error", "message": f"音量{err}"}, 400

    if not text.strip() and not ssml.strip():
        return {"result": "error", "message": "请输入要转换的文字"}, 400

    status, final_file, srt_file, message, logs = create_audio(
        text=text,
        voice_input=voice,
        rate=rate,
        pitch=pitch,
        volume=volume,
        ssml=ssml,
        output_format=output_format,
        generate_subtitles=generate_subtitles,
        file_name=file_name,
    )
    if status != "success":
        code = 400 if ("限制" in message or "无效" in message or "过多" in message) else 500
        return {"result": "error", "message": message, "console": "\n".join(logs)}, code

    disk_audio = os.path.basename(final_file)
    friendly_audio = f"{file_name}.{output_format}"
    response_data = {
        "result": "success",
        "message": "",
        "file_url": url_for("download_file", filename=disk_audio, name=friendly_audio, _external=True),
        "play_url": url_for("download_file", filename=disk_audio, inline="1", _external=True),
        "download_name": friendly_audio,
        "console": "\n".join(logs),
    }
    if srt_file and os.path.exists(srt_file):
        disk_srt = os.path.basename(srt_file)
        friendly_srt = f"{file_name}.srt"
        response_data["srt_url"] = url_for("download_file", filename=disk_srt, name=friendly_srt, _external=True)
        with open(srt_file, "r", encoding="utf-8") as sf:
            response_data["srt_content"] = sf.read()
    return response_data, 200


# ==============================================================================
# Core STT Engine (Vosk Singleton + Concurrency Guard + SRT Generation)
# ==============================================================================
def get_vosk_model():
    global _vosk_model
    if VoskModel is None:
        return None
    if _vosk_model is not None:
        return _vosk_model
    with _vosk_model_lock:
        if _vosk_model is None and os.path.exists(VOSK_MODEL_PATH):
            logger.info("Loading Vosk model (singleton) from %s ...", VOSK_MODEL_PATH)
            _vosk_model = VoskModel(VOSK_MODEL_PATH)
    return _vosk_model


def _build_srt_from_words(words, max_chars_per_cue=18, max_gap=0.8):
    if not words:
        return ""
    cues = []
    cur_words = []
    cur_len = 0
    for w in words:
        word_text = (w.get("word") or "").strip()
        if not word_text:
            continue
        if cur_words:
            gap = w["start"] - cur_words[-1]["end"]
            if gap > max_gap or cur_len + len(word_text) > max_chars_per_cue:
                cues.append((cur_words[0]["start"], cur_words[-1]["end"], " ".join(x["word"] for x in cur_words)))
                cur_words = []
                cur_len = 0
        cur_words.append(w)
        cur_len += len(word_text)
    if cur_words:
        cues.append((cur_words[0]["start"], cur_words[-1]["end"], " ".join(x["word"] for x in cur_words)))

    lines = []
    for idx, (start, end, text) in enumerate(cues, 1):
        lines.append(f"{idx}\n{_format_srt_time(start)} --> {_format_srt_time(end)}\n{text}")
    return "\n\n".join(lines) + ("\n" if lines else "")


def speech_to_text(audio_file, logs):
    model = get_vosk_model()
    if model is None:
        logs.append("[ERROR] Vosk 模型未找到，请确认 vosk-model-small-cn-0.22 已放置在项目根目录")
        return None, None, "模型未找到"

    rec = KaldiRecognizer(model, 16000)
    rec.SetWords(True)

    segments_text = []
    all_words = []
    with wave.open(audio_file, "rb") as wf:
        if wf.getnchannels() != 1 or wf.getsampwidth() != 2 or wf.getframerate() != 16000:
            logs.append("[ERROR] 音频格式必须为单声道 16kHz 16-bit WAV")
            return None, None, "音频格式错误"

        while True:
            data = wf.readframes(4000)
            if not data:
                break
            if rec.AcceptWaveform(data):
                res = json.loads(rec.Result())
                if res.get("text"):
                    segments_text.append(res["text"])
                if res.get("result"):
                    all_words.extend(res["result"])

        final_res = json.loads(rec.FinalResult())
        if final_res.get("text"):
            segments_text.append(final_res["text"])
        if final_res.get("result"):
            all_words.extend(final_res["result"])

    transcription = " ".join(segments_text).strip()
    srt_content = _build_srt_from_words(all_words)
    logs.append(f"[OK] 转写完成，共 {len(transcription)} 字符")
    return transcription, srt_content, None


# ==============================================================================
# Error Handlers
# ==============================================================================
@app.errorhandler(413)
def handle_file_too_large(_e):
    return jsonify({
        "result": "error",
        "message": f"上传文件过大，最大支持 {MAX_UPLOAD_MB} MB",
    }), 413


# ==============================================================================
# Routes
# ==============================================================================
@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "ffmpeg": check_ffmpeg_installed(),
        "vosk_ready": os.path.exists(VOSK_MODEL_PATH) and VoskModel is not None,
        "limits": {
            "max_tts_chars": MAX_TTS_CHARS,
            "max_upload_mb": MAX_UPLOAD_MB,
            "max_stt_seconds": MAX_STT_SECONDS,
            "file_ttl_seconds": FILE_TTL_SECONDS,
            "rate_limit_per_min": RATE_LIMIT_PER_MIN,
        },
    })


@app.route("/api/voices", methods=["GET"])
def api_voices():
    refresh = parse_bool(request.args.get("refresh"))
    voices = get_all_voices(force_refresh=refresh)
    return jsonify({
        "result": "success",
        "count": len(voices),
        "refreshing": _voices_refreshing,
        "voices": voices,
    })


@app.route("/api/voice-preview", methods=["GET"])
def api_voice_preview():
    voice_param = request.args.get("voice") or DEFAULT_VOICE
    voice = resolve_voice(voice_param)
    if not voice:
        return jsonify({"result": "error", "message": "无效的语音参数"}), 400

    sample_file = os.path.join(app.config["SAMPLES_FOLDER"], f"sample_{secure_filename(voice)}.mp3")
    if not (os.path.exists(sample_file) and os.path.getsize(sample_file) > 512):
        ok, retry_after = check_rate_limit()
        if not ok:
            return jsonify({"result": "error", "message": f"请求过于频繁，请 {retry_after} 秒后再试"}), 429

        locale = voice.lower()
        if locale.startswith("zh-hk"):
            sample_text = "你好，歡迎試聽呢個語音效果。"
        elif locale.startswith("zh-"):
            sample_text = "你好，欢迎试听当前语音效果，希望你喜欢。"
        elif locale.startswith("ja-"):
            sample_text = "こんにちは、音声のプレビューへようこそ。"
        elif locale.startswith("es-"):
            sample_text = "Hola, esta es una muestra de voz."
        else:
            sample_text = "Hello, this is a preview of the selected voice."

        try:
            asyncio.run(_synthesize_single_async(sample_text, voice, "+0%", "+0Hz", "+0%", sample_file))
        except Exception as exc:
            delete_file_if_exists(sample_file)
            return jsonify({"result": "error", "message": f"试听生成失败：{exc}"}), 500

    return send_from_directory(app.config["SAMPLES_FOLDER"], os.path.basename(sample_file), mimetype="audio/mpeg")


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        ok, retry_after = check_rate_limit()
        if not ok:
            return jsonify({"result": "error", "message": f"请求过于频繁，请 {retry_after} 秒后再试"}), 429

        params = request.form.to_dict()
        params["generate_subtitles"] = "generate_subtitles" in request.form

        text_file = request.files.get("text_file")
        if text_file and text_file.filename and text_file.filename.lower().endswith(".txt"):
            try:
                params["text"] = text_file.read().decode("utf-8-sig")
            except UnicodeDecodeError:
                return jsonify({"result": "error", "message": "TXT 文件请使用 UTF-8 编码"}), 400

        response_data, status_code = process_tts_request(params)
        return jsonify(response_data), status_code

    return render_template(
        "index.html",
        voiceChoices=voiceChoices,
        max_tts_chars=MAX_TTS_CHARS,
        max_upload_mb=MAX_UPLOAD_MB,
        file_ttl_minutes=max(1, FILE_TTL_SECONDS // 60),
    )


@app.route("/api/tts", methods=["POST"])
def tts():
    ok, retry_after = check_rate_limit()
    if not ok:
        return jsonify({"result": "error", "message": f"请求过于频繁，请 {retry_after} 秒后再试"}), 429

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"result": "error", "message": "请求体必须是 JSON 对象"}), 400

    response_data, status_code = process_tts_request(data)
    return jsonify(response_data), status_code


@app.route("/v1/audio/speech", methods=["POST"])
def openai_audio_speech():
    """OpenAI-compatible TTS endpoint (free Edge TTS backend, optional API_TOKEN auth)."""
    if API_TOKEN:
        auth = request.headers.get("Authorization", "")
        if auth != f"Bearer {API_TOKEN}":
            return jsonify({"error": {"message": "Invalid API token", "type": "authentication_error"}}), 401

    ok, retry_after = check_rate_limit()
    if not ok:
        return jsonify({"error": {"message": f"Rate limit exceeded. Retry in {retry_after}s"}}), 429

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": {"message": "Invalid JSON body"}}), 400

    text = (data.get("input") or "").strip()
    if not text:
        return jsonify({"error": {"message": "'input' is required"}}), 400

    voice = data.get("voice") or DEFAULT_VOICE
    fmt = (data.get("response_format") or "mp3").strip().lower()
    if fmt not in SUPPORTED_OUTPUT_FORMATS:
        fmt = "mp3"

    speed = data.get("speed", 1.0)
    try:
        speed_val = max(0.25, min(2.0, float(speed)))
        rate_pct = int(round((speed_val - 1.0) * 100))
        rate_str = f"{rate_pct:+d}%"
    except (TypeError, ValueError):
        rate_str = "+0%"

    status, final_file, _srt, message, _logs = create_audio(
        text=text,
        voice_input=voice,
        rate=rate_str,
        output_format=fmt,
        generate_subtitles=False,
        file_name="speech",
    )
    if status != "success":
        return jsonify({"error": {"message": message}}), 500

    try:
        with open(final_file, "rb") as f:
            audio_bytes = f.read()
        mimetype = "audio/wav" if fmt == "wav" else "audio/mpeg"
        return Response(audio_bytes, mimetype=mimetype)
    finally:
        delete_file_if_exists(final_file)


@app.route("/stt", methods=["POST"])
def stt():
    ok, retry_after = check_rate_limit()
    if not ok:
        return jsonify({"result": "error", "message": f"请求过于频繁，请 {retry_after} 秒后再试"}), 429

    if "audio_file" not in request.files:
        return jsonify({"result": "error", "message": "未上传音频文件"}), 400

    audio_file = request.files["audio_file"]
    if not audio_file.filename:
        return jsonify({"result": "error", "message": "文件名为空"}), 400

    ext = os.path.splitext(audio_file.filename)[1].lower()
    if ext not in SUPPORTED_STT_EXTENSIONS:
        return jsonify({
            "result": "error",
            "message": f"不支持的音频格式（支持 {', '.join(SUPPORTED_STT_EXTENSIONS)}）",
        }), 400

    if not _stt_semaphore.acquire(timeout=2):
        return jsonify({
            "result": "error",
            "message": "当前语音转写排队中，请几秒后重试",
        }), 503

    logs = []
    job_id = uuid.uuid4().hex[:10]
    audio_path = os.path.join(app.config["UPLOAD_FOLDER"], f"stt_{job_id}{ext}")
    wav_path = os.path.join(app.config["UPLOAD_FOLDER"], f"stt_{job_id}_16k.wav")

    try:
        audio_file.save(audio_path)
        logs.append(f"[STT] 已接收文件: {audio_file.filename} ({os.path.getsize(audio_path) / 1024:.1f} KB)")

        # Always normalize to 16kHz 16-bit mono WAV and cap duration to protect 2H2G CPU/RAM
        cmd = [
            get_ffmpeg_command(),
            "-i", audio_path,
            "-t", str(MAX_STT_SECONDS),
            "-ac", "1",
            "-ar", "16000",
            "-sample_fmt", "s16",
            "-y",
            wav_path,
        ]
        try:
            subprocess.run(cmd, check=True, capture_output=True, text=True)
        except subprocess.CalledProcessError as e:
            logs.append(f"[ERROR] FFmpeg 转码失败: {e.stderr}")
            return jsonify({"result": "error", "message": "音频转换失败，请检查文件是否损坏", "console": "\n".join(logs)}), 500

        transcription, srt_content, err = speech_to_text(wav_path, logs)
        if err:
            return jsonify({"result": "error", "message": err, "console": "\n".join(logs)}), 400

        return jsonify({
            "result": "success",
            "transcription": transcription,
            "srt_content": srt_content,
            "console": "\n".join(logs),
        })
    except Exception as e:
        logger.exception("STT error")
        logs.append(f"[ERROR] 语音识别异常: {e}")
        return jsonify({"result": "error", "message": f"语音识别失败：{e}", "console": "\n".join(logs)}), 500
    finally:
        _stt_semaphore.release()
        delete_file_if_exists(audio_path)
        delete_file_if_exists(wav_path)


@app.route("/download/<filename>")
def download_file(filename):
    safe_filename = os.path.basename(filename)
    inline = parse_bool(request.args.get("inline"))
    friendly_name = request.args.get("name")
    if inline:
        return send_from_directory(app.config["TTS_FOLDER"], safe_filename, as_attachment=False)
    if friendly_name:
        return send_from_directory(
            app.config["TTS_FOLDER"],
            safe_filename,
            as_attachment=True,
            download_name=os.path.basename(friendly_name),
        )
    return send_from_directory(app.config["TTS_FOLDER"], safe_filename, as_attachment=True)


if __name__ == "__main__":
    ensure_ffmpeg()
    if not os.path.exists(VOSK_MODEL_PATH):
        logger.warning("Vosk 模型未找到 (%s)，STT 功能将不可用，TTS 仍可正常使用。", VOSK_MODEL_PATH)
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "2024"))
    debug = parse_bool(os.environ.get("DEBUG", "false"))
    print(f"服务器正在运行，请访问：http://127.0.0.1:{port}")
    app.run(port=port, host=host, debug=debug)
