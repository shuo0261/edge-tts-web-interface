# Edge TTS Web Interface (MOML Voice)

**[中文](README.md)** | **[English](README.en.md)** | **[Live Demo](https://tts.lp0.cc)**

---

A free, open-source, self-hosted Flask web workspace combining Microsoft Edge Text-to-Speech (TTS) and offline Vosk Speech-to-Text (STT). Engineered specifically to run reliably on low-resource **2 vCPU / 2 GB RAM (2H2G)** servers with zero external CDN dependencies.

## Data Retention & Privacy

- **Temporary Storage & Automatic Cleanup**:
  - This project **does not use a database** and does not permanently store any user text or history (the Web UI history is stored strictly in your own browser's `localStorage`).
  - Generated TTS audio and subtitle files are briefly stored in a **temporary directory on the server** and are automatically deleted by a background cleanup worker (runs every 5 minutes, default retention **30 minutes**, configurable via `FILE_TTL_SECONDS`).
  - Audio uploaded or recorded for STT is **deleted immediately** after transcription finishes.
- **Why are generated files stored temporarily?**
  1. **Online playback & downloading**: Browser `<audio>` playback (including seeking) and downloading the generated audio/SRT files require serving the file via a temporary URL;
  2. **Multi-user isolation**: Each task uses an isolated UUID filename so concurrent users never overwrite each other's output;
  3. **Low-spec disk safety & privacy**: Keeps disk usage bounded on 2H2G servers while minimizing data retention.
- **Self-Hosting Recommendation**: If you have any privacy concerns regarding sensitive text or audio, you are welcome to clone this [GitHub repository](https://github.com/shuo0261/edge-tts-web-interface) and run it locally or deploy your own private instance (one-command Docker Compose supported).

## Features

- **Text-to-Speech (TTS)**:
  - Calls `edge-tts` directly via its async Python API (no subprocess overhead); ships with 17 curated built-in voices and dynamically refreshes **300+ free Edge Neural voices** in the background with language filtering, search, and voice sample preview
  - **Multi-speaker dialogue & custom pauses** (e.g. `[xiaoxiao] Hello [pause:1s]` / `[yunxi] Welcome`), stitched losslessly with FFmpeg stream copy (`-c copy`) at near-zero CPU cost
  - Visual sliders for rate, pitch, and volume with saved preferences and browser-local history (zero server storage used)
  - Import `.txt` directly into the editor with live character count and duration estimate
  - Output MP3 or WAV with optional **synchronized highlighting SRT subtitle preview** directly under the player
  - Includes `/api/tts` and an **OpenAI-compatible `/v1/audio/speech`** endpoint (with optional `API_TOKEN` auth)

- **Speech-to-Text (STT)**:
  - Upload WAV, MP3, M4A, OGG, WEBM, or FLAC audio, or **record directly from your browser microphone** (requires HTTPS on public domains)
  - Global singleton Vosk model with concurrency semaphore to prevent OOM on 2H2G servers
  - Word-level timestamp SRT export, editable output, one-click copy, TXT/SRT download, and **one-click Send to TTS**

- **2H2G Web Deployment & Hardening**:
  - Multi-user UUID file isolation with background TTL cleanup (default 30 min)
  - Built-in per-IP rate limiting, max text length, max upload size, and max STT duration caps
  - Ready-to-use `docker-compose.yml` (Gunicorn 1 worker × 4 threads + memory cap) and `/health` endpoint

- **UI**:
  - Zero external CDN dependencies, Chinese/English toggle, and dark mode

---

## Installation & Deployment

### Prerequisites

- **FFmpeg**: Used for audio conversion and lossless concatenation (auto-detected locally; bundled in Docker).
- **Vosk Offline Model**: Required for STT. Download `vosk-model-small-cn-0.22.zip` and extract it to `vosk-model-small-cn-0.22/` in the project root (TTS still works without it):
  - Download: `https://alphacephei.com/vosk/models/vosk-model-small-cn-0.22.zip`

### Running Locally

```sh
git clone https://github.com/shuo0261/edge-tts-web-interface.git
cd edge-tts-web-interface
pip install -r requirements.txt --no-cache-dir
python app.py
```

Open `http://127.0.0.1:2024` in your browser.

### Docker Compose Deployment (Recommended for 2H2G)

1. Clone the repo and extract `vosk-model-small-cn-0.22` into the project root.
2. Adjust environment variables in [docker-compose.yml](docker-compose.yml) if needed (e.g. set `API_TOKEN`).
3. Build and start:
   ```sh
   docker compose up -d --build
   ```
4. Verify health:
   ```sh
   docker compose ps
   curl http://127.0.0.1:2024/health
   ```

> **Note**: [docker-compose.yml](docker-compose.yml) binds to `127.0.0.1:2024` by default for use behind Nginx/Caddy, caps container memory at `1500m`, and runs Gunicorn with 1 worker × 4 threads so the Vosk model is only loaded once in memory. Change ports to `"2024:2024"` if exposing directly.

### Reverse Proxy & HTTPS Templates

> Browser microphone recording (`MediaRecorder`) **requires HTTPS** on non-localhost domains. Use Caddy (automatic HTTPS) or Nginx.

#### Option 1: Caddy (Recommended — Automatic HTTPS)

Edit `/etc/caddy/Caddyfile`:

```caddyfile
voice.example.com {
    encode gzip zstd
    reverse_proxy 127.0.0.1:2024 {
        header_up X-Forwarded-For {remote_host}
        header_up X-Forwarded-Proto {scheme}
    }
}
```

Reload: `sudo systemctl reload caddy`.

#### Option 2: Nginx

Edit `/etc/nginx/conf.d/edge-tts.conf`:

```nginx
server {
    listen 80;
    server_name voice.example.com;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl http2;
    server_name voice.example.com;

    ssl_certificate     /etc/letsencrypt/live/voice.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/voice.example.com/privkey.pem;

    # Slightly larger than MAX_UPLOAD_MB (default 10MB)
    client_max_body_size 12m;

    location / {
        proxy_pass http://127.0.0.1:2024;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # Prevent timeouts during long synthesis or transcription
        proxy_connect_timeout 30s;
        proxy_read_timeout 120s;
        proxy_send_timeout 120s;
    }
}
```

Test and reload: `sudo nginx -t && sudo systemctl reload nginx`.

---

## Environment Variables (2H2G Tuning)

| Variable | Default | Description |
|---|---|---|
| `MAX_TTS_CHARS` | `3000` | Max characters per TTS request |
| `MAX_UPLOAD_MB` | `10` | Max upload size for STT (MB) |
| `MAX_STT_SECONDS` | `300` | Max audio duration for STT (seconds) |
| `MAX_SCRIPT_SEGMENTS` | `30` | Max segments in multi-speaker/pause scripts |
| `FILE_TTL_SECONDS` | `1800` | TTL for generated files before auto-cleanup (seconds) |
| `RATE_LIMIT_PER_MIN` | `20` | Max requests per minute per IP (`0` disables) |
| `STT_MAX_CONCURRENCY` | `1` | Max concurrent STT jobs (keep `1` on 2H2G) |
| `TTS_MAX_CONCURRENCY` | `4` | Max concurrent TTS jobs |
| `API_TOKEN` | empty | Optional Bearer token protecting `/v1/audio/speech` |

---

## Usage

### Multi-Speaker Dialogue & Pauses

Use `[voice]` tags and `[pause:Xs]` (or `[停顿Xs]`) in the text input:

```text
[xiaoxiao] Welcome to MOML Voice! [pause:0.8s]
[yunxi] You can mix multiple speakers and pauses effortlessly.
```

### API Endpoints

#### 1. `POST /api/tts`
```json
{
    "text": "Hello, world",
    "file_name": "test",
    "voice": "amy",
    "output_format": "mp3",
    "rate": "+0%",
    "pitch": "+0Hz",
    "volume": "+0%",
    "generate_subtitles": true
}
```
- `voice` accepts any short ID below, Chinese alias, or full Edge `ShortName` (e.g. `en-US-JennyNeural`, `zh-CN-XiaoxiaoNeural`).

#### 2. `POST /v1/audio/speech` (OpenAI-Compatible)
- Send `Authorization: Bearer <API_TOKEN>` if `API_TOKEN` is configured.
```json
{
    "model": "tts-1",
    "input": "Hello from free Edge TTS",
    "voice": "alloy",
    "response_format": "mp3",
    "speed": 1.0
}
```
- Maps OpenAI voices (`alloy`/`echo`/`fable`/`onyx`/`nova`/`shimmer`) and also accepts any Edge voice ID or `ShortName`.

#### 3. `POST /stt`
- `multipart/form-data` with field `audio_file` (`wav / mp3 / m4a / ogg / webm / flac`).
- Returns `transcription` and `srt_content`.

#### 4. `GET /api/voices` & `GET /health`
- `/api/voices`: Returns all available Edge voices (cached for 24h).
- `/health`: Returns service health, FFmpeg/Vosk readiness, and active limits.

### Curated Featured Voices (300+ total available in the UI filter)

| ID | Voice Name | Language |
|---|---|---|
| xiaoxiao | zh-CN-XiaoxiaoNeural | Chinese (Mandarin · F) |
| xiaoyi | zh-CN-XiaoyiNeural | Chinese (Mandarin · F) |
| yunjian | zh-CN-YunjianNeural | Chinese (Mandarin · M) |
| yunxi | zh-CN-YunxiNeural | Chinese (Mandarin · M) |
| yunxia | zh-CN-YunxiaNeural | Chinese (Mandarin · M) |
| yunyang | zh-CN-YunyangNeural | Chinese (Mandarin · M) |
| xiaobei | zh-CN-liaoning-XiaobeiNeural | Chinese (Liaoning · F) |
| xiaoni | zh-CN-shaanxi-XiaoniNeural | Chinese (Shaanxi · F) |
| hiugaai | zh-HK-HiuGaaiNeural | Chinese (Cantonese · F) |
| hiumaan | zh-HK-HiuMaanNeural | Chinese (Cantonese · F) |
| wanlung | zh-HK-WanLungNeural | Chinese (Cantonese · M) |
| hsiaochen | zh-TW-HsiaoChenNeural | Chinese (Taiwan · F) |
| hsioayu | zh-TW-HsiaoYuNeural | Chinese (Taiwan · F) |
| yunjhe | zh-TW-YunJheNeural | Chinese (Taiwan · M) |
| amy | en-US-AriaNeural | English (US · F) |
| nanami | ja-JP-NanamiNeural | Japanese (F) |
| luna | es-ES-ElviraNeural | Spanish (F) |

---

## Contribution & License

Issues and pull requests are welcome. Licensed under the MIT License — see [LICENSE](LICENSE).
