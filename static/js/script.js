const translations = {
    zh: {
        metaTitle: '文字转语音 & 语音转文字工具',
        switchLanguage: '切换语言',
        toggleTheme: '切换主题',
        closePlayer: '关闭播放器',
        eyebrow: '免费在线语音工作台',
        title: '语音与文字转换工具',
        subtitle: '输入文字生成语音（支持多角色与停顿），也可以上传或录音转写文本。',
        privacyNoticeText: '提示：生成的音频和字幕会短暂保存在服务器临时目录（约 {ttl} 分钟后自动清理，仅用于在线试听与下载；语音转文字上传的文件在转写完成后立即删除，本站不使用数据库留存任何文本）。如有隐私顾虑，欢迎前往 ',
        privacyRepoLink: 'GitHub 仓库自行部署',
        privacyNoticeEnd: '。',
        closeNotice: '关闭提示',
        tabTTS: '文字转语音',
        tabSTT: '语音转文字',
        labelInput: '输入文本',
        uploadTxt: '导入 TXT',
        textPlaceholder: '请输入要合成的内容... 支持 [停顿1s] 或多角色 [晓晓] 你好',
        tagPause: '+ 停顿1s',
        tagDialogue: '多角色示例',
        labelFilename: '文件名',
        labelVoice: '选择语音',
        filterFeatured: '精选常用',
        filterZh: '中文',
        filterEn: 'English',
        filterJa: '日本語',
        filterAll: '全部音色',
        voiceSearchPlaceholder: '搜索音色...',
        btnSampleVoice: '试听',
        labelRate: '语速',
        labelPitch: '音调',
        labelVolume: '音量',
        labelAdvanced: '高级参数（语速 / 音调 / 音量）',
        btnResetParams: '恢复默认',
        labelSubtitle: '生成同步字幕 (SRT)',
        btnGenerate: '生成语音',
        btnGenerating: '生成中...',
        btnPreview: '重播',
        done: '完成',
        downloadAudio: '下载音频',
        downloadSubtitle: '下载字幕',
        labelHistory: '本地历史记录',
        btnClearHistory: '清空历史',
        historyEmpty: '暂无本地历史记录（仅保存在当前浏览器）',
        btnReuse: '回填',
        recordIdle: '可使用麦克风直接录音转写',
        recordActive: '正在录音',
        recordReady: '已录制音频，点击下方开始转换',
        recordUnsupported: '当前浏览器不支持麦克风录音（需 HTTPS 或 localhost）',
        btnRecord: '开始录音',
        btnStopRecord: '停止录音',
        labelUploadTip: '点击或拖拽上传音频',
        supportAudio: '支持 WAV、MP3、M4A、OGG、WEBM、FLAC',
        btnConvert: '开始转换',
        btnConverting: '转写中...',
        btnClear: '清空重置',
        labelResult: '转换结果（可直接编辑）',
        btnCopy: '复制文本',
        btnCopied: '已复制',
        saveText: '下载 TXT',
        saveSrt: '下载 SRT',
        btnSendToTTS: '发送到配音',
        noAudio: '请先生成语音',
        labelConsole: '运行日志',
        ready: '[系统] 已就绪...',
        processingTTS: '正在生成语音...',
        transcribing: '正在转写音频...',
        uploadRequired: '请上传或录制音频文件',
        unsupportedFormat: '格式不支持（仅限 WAV、MP3、M4A、OGG、WEBM、FLAC）',
        fileTooLarge: '文件体积超出限制',
        textTooLong: '文本长度超出上限',
        langCode: 'CN',
        htmlLang: 'zh-CN'
    },
    en: {
        metaTitle: 'Text to Speech & Speech to Text Tool',
        switchLanguage: 'Switch language',
        toggleTheme: 'Toggle theme',
        closePlayer: 'Close player',
        eyebrow: 'Free online voice workspace',
        title: 'Voice & Text Converter',
        subtitle: 'Generate speech from text (supports multi-speaker & pauses), or upload / record audio to transcribe.',
        privacyNoticeText: 'Notice: Generated audio and subtitles are temporarily stored on the server for online playback and download, and are automatically deleted after ~{ttl} min (uploaded STT files are deleted immediately after transcription; no database is used). If you have privacy concerns, you can self-host from our ',
        privacyRepoLink: 'GitHub repository',
        privacyNoticeEnd: '.',
        closeNotice: 'Dismiss notice',
        tabTTS: 'Text to Speech',
        tabSTT: 'Speech to Text',
        labelInput: 'Input Text',
        uploadTxt: 'Import TXT',
        textPlaceholder: 'Enter content to synthesize... Supports [pause:1s] or [xiaoxiao] Hello',
        tagPause: '+ Pause 1s',
        tagDialogue: 'Dialogue Demo',
        labelFilename: 'Filename',
        labelVoice: 'Select Voice',
        filterFeatured: 'Featured',
        filterZh: 'Chinese',
        filterEn: 'English',
        filterJa: 'Japanese',
        filterAll: 'All Voices',
        voiceSearchPlaceholder: 'Search voices...',
        btnSampleVoice: 'Sample',
        labelRate: 'Rate',
        labelPitch: 'Pitch',
        labelVolume: 'Volume',
        labelAdvanced: 'Advanced Settings (Rate / Pitch / Volume)',
        btnResetParams: 'Reset Defaults',
        labelSubtitle: 'Generate synced subtitles (SRT)',
        btnGenerate: 'Generate Speech',
        btnGenerating: 'Generating...',
        btnPreview: 'Replay',
        done: 'Completed',
        downloadAudio: 'Download Audio',
        downloadSubtitle: 'Download Subtitles',
        labelHistory: 'Local History',
        btnClearHistory: 'Clear History',
        historyEmpty: 'No local history yet (stored only in your browser)',
        btnReuse: 'Reuse',
        recordIdle: 'Record directly from your microphone',
        recordActive: 'Recording',
        recordReady: 'Audio recorded — click Start Conversion below',
        recordUnsupported: 'Microphone recording requires HTTPS or localhost',
        btnRecord: 'Record',
        btnStopRecord: 'Stop',
        labelUploadTip: 'Click or drag audio here',
        supportAudio: 'Supports WAV, MP3, M4A, OGG, WEBM, FLAC',
        btnConvert: 'Start Conversion',
        btnConverting: 'Transcribing...',
        btnClear: 'Clear & Reset',
        labelResult: 'Transcription Result (Editable)',
        btnCopy: 'Copy',
        btnCopied: 'Copied',
        saveText: 'Download TXT',
        saveSrt: 'Download SRT',
        btnSendToTTS: 'Send to TTS',
        noAudio: 'Please generate audio first',
        labelConsole: 'Runtime Log',
        ready: '[System] Ready...',
        processingTTS: 'Processing TTS...',
        transcribing: 'Transcribing audio...',
        uploadRequired: 'Please upload or record an audio file',
        unsupportedFormat: 'Unsupported format (WAV, MP3, M4A, OGG, WEBM, FLAC)',
        fileTooLarge: 'File size exceeds limit',
        textTooLong: 'Text length exceeds limit',
        langCode: 'EN',
        htmlLang: 'en'
    }
};

const HISTORY_KEY = 'moml_tts_history_v1';
const PREFS_KEY = 'moml_tts_prefs_v1';
const MAX_HISTORY_ITEMS = 10;

let sttDownloadUrl = null;
let sttSrtDownloadUrl = null;
let allVoices = [];
let activeSubtitleCues = [];
let mediaRecorder = null;
let recordedChunks = [];
let recordedBlob = null;
let recordTimer = null;
let recordStartAt = 0;

function getLimits() {
    const maxChars = parseInt(document.body.dataset.maxChars || '3000', 10);
    const maxUploadMb = parseInt(document.body.dataset.maxUploadMb || '10', 10);
    return { maxChars, maxUploadMb };
}

function getCurrentLang() {
    return localStorage.getItem('language') || 'zh';
}

function t(key) {
    const lang = getCurrentLang();
    return translations[lang][key] || translations.zh[key] || key;
}

function updateLanguage(lang) {
    const pack = translations[lang] || translations.zh;
    document.documentElement.lang = pack.htmlLang;
    document.title = pack.metaTitle;

    document.querySelectorAll('[data-i18n]').forEach((el) => {
        const key = el.dataset.i18n;
        if (pack[key]) el.textContent = pack[key];
    });

    document.querySelectorAll('[data-i18n-placeholder]').forEach((el) => {
        const key = el.dataset.i18nPlaceholder;
        if (pack[key]) el.placeholder = pack[key];
    });

    document.querySelectorAll('[data-i18n-title]').forEach((el) => {
        const key = el.dataset.i18nTitle;
        if (pack[key]) el.title = pack[key];
    });

    const langDisplay = document.getElementById('current-lang-display');
    if (langDisplay) langDisplay.textContent = pack.langCode;

    if (allVoices.length > 0) {
        updateVoiceFilterCounts();
        renderVoiceOptions();
    } else {
        document.querySelectorAll('#voice option').forEach((option) => {
            const label = option.dataset[`label${lang.charAt(0).toUpperCase()}${lang.slice(1)}`];
            if (label) option.textContent = label;
        });
    }

    renderLocalHistory();
    updateCharCount();

    const privacyTextEl = document.getElementById('privacy-notice-text');
    if (privacyTextEl && pack.privacyNoticeText) {
        const ttl = document.body.dataset.ttlMinutes || '30';
        privacyTextEl.textContent = pack.privacyNoticeText.replace('{ttl}', ttl);
    }

    const consoleDiv = document.getElementById('console');
    if (consoleDiv && /^\[(System|系统)\]/.test(consoleDiv.innerText.trim())) {
        consoleDiv.innerText = pack.ready;
    }
}

function enableDarkMode() {
    document.body.classList.add('dark-mode');
    localStorage.setItem('theme', 'dark-mode');
    document.getElementById('sun-display').style.display = 'none';
    document.getElementById('moon-display').style.display = 'inline-block';
}

function disableDarkMode() {
    document.body.classList.remove('dark-mode');
    localStorage.setItem('theme', 'light-mode');
    document.getElementById('sun-display').style.display = 'inline-block';
    document.getElementById('moon-display').style.display = 'none';
}

/* ==========================================================================
   Voice Catalog & Sample Preview
   ========================================================================== */
function loadDynamicVoices(retry = 0) {
    fetch('/api/voices')
        .then((res) => res.json())
        .then((data) => {
            if (data.result === 'success' && Array.isArray(data.voices) && data.voices.length > 0) {
                allVoices = data.voices;
                updateVoiceFilterCounts();
                renderVoiceOptions();
                if (data.refreshing && retry < 3) {
                    setTimeout(() => loadDynamicVoices(retry + 1), 2500);
                }
            }
        })
        .catch(() => {});
}

function updateVoiceFilterCounts() {
    if (!allVoices.length) return;
    const filterEl = document.getElementById('voice-locale-filter');
    if (!filterEl) return;
    const counts = {
        featured: allVoices.filter((v) => v.featured).length,
        zh: allVoices.filter((v) => v.locale.toLowerCase().startsWith('zh-')).length,
        en: allVoices.filter((v) => v.locale.toLowerCase().startsWith('en-')).length,
        ja: allVoices.filter((v) => v.locale.toLowerCase().startsWith('ja-')).length,
        all: allVoices.length
    };
    const keyMap = {
        featured: 'filterFeatured',
        zh: 'filterZh',
        en: 'filterEn',
        ja: 'filterJa',
        all: 'filterAll'
    };
    [...filterEl.options].forEach((opt) => {
        const key = keyMap[opt.value];
        if (key && counts[opt.value] !== undefined) {
            opt.textContent = `${t(key)} (${counts[opt.value]})`;
        }
    });
}

function renderVoiceOptions() {
    const select = document.getElementById('voice');
    const filter = document.getElementById('voice-locale-filter').value;
    const query = (document.getElementById('voice-search').value || '').trim().toLowerCase();
    const currentValue = select.value;
    const lang = getCurrentLang();

    const filtered = allVoices.filter((v) => {
        if (filter === 'featured' && !v.featured) return false;
        if (filter === 'zh' && !v.locale.toLowerCase().startsWith('zh-')) return false;
        if (filter === 'en' && !v.locale.toLowerCase().startsWith('en-')) return false;
        if (filter === 'ja' && !v.locale.toLowerCase().startsWith('ja-')) return false;
        if (query) {
            const hay = `${v.id} ${v.short_name} ${v.label_zh} ${v.label_en} ${v.locale}`.toLowerCase();
            if (!hay.includes(query)) return false;
        }
        return true;
    });

    if (filtered.length === 0) {
        select.innerHTML = `<option value="">--</option>`;
        return;
    }

    select.innerHTML = '';
    filtered.forEach((v) => {
        const opt = document.createElement('option');
        opt.value = v.id;
        opt.textContent = lang === 'en' ? v.label_en : v.label_zh;
        select.appendChild(opt);
    });

    if (filtered.some((v) => v.id === currentValue)) {
        select.value = currentValue;
    }
}

function previewSelectedVoice() {
    const voice = document.getElementById('voice').value;
    if (!voice) return;
    const sampleAudio = document.getElementById('voice-sample-audio');
    const btn = document.getElementById('btn-voice-sample');
    btn.classList.add('disabled');
    sampleAudio.src = `/api/voice-preview?voice=${encodeURIComponent(voice)}`;
    sampleAudio.play()
        .catch((err) => showConsole(`Error: ${err.message}`))
        .finally(() => btn.classList.remove('disabled'));
}

/* ==========================================================================
   Sliders, Preferences & Text Helpers
   ========================================================================== */
function syncSlidersToInputs(save = true) {
    const rateNum = parseInt(document.getElementById('rate-range').value, 10) || 0;
    const pitchNum = parseInt(document.getElementById('pitch-range').value, 10) || 0;
    const volNum = parseInt(document.getElementById('volume-range').value, 10) || 0;

    const rateStr = `${rateNum >= 0 ? '+' : ''}${rateNum}%`;
    const pitchStr = `${pitchNum >= 0 ? '+' : ''}${pitchNum}Hz`;
    const volStr = `${volNum >= 0 ? '+' : ''}${volNum}%`;

    document.getElementById('rate-val').textContent = rateStr;
    document.getElementById('pitch-val').textContent = pitchStr;
    document.getElementById('volume-val').textContent = volStr;

    document.getElementById('rateLabelif').value = rateStr;
    document.getElementById('pitch').value = pitchStr;
    document.getElementById('volume').value = volStr;

    if (save) {
        localStorage.setItem(PREFS_KEY, JSON.stringify({
            rate: rateNum,
            pitch: pitchNum,
            volume: volNum,
            voice: document.getElementById('voice').value
        }));
    }
}

function restorePrefs() {
    try {
        const raw = localStorage.getItem(PREFS_KEY);
        if (!raw) return;
        const prefs = JSON.parse(raw);
        if (Number.isFinite(prefs.rate)) document.getElementById('rate-range').value = prefs.rate;
        if (Number.isFinite(prefs.pitch)) document.getElementById('pitch-range').value = prefs.pitch;
        if (Number.isFinite(prefs.volume)) document.getElementById('volume-range').value = prefs.volume;
        syncSlidersToInputs(false);
    } catch (_e) {}
}

function resetProsodySliders() {
    document.getElementById('rate-range').value = 0;
    document.getElementById('pitch-range').value = 0;
    document.getElementById('volume-range').value = 0;
    syncSlidersToInputs(true);
}

function updateCharCount() {
    const textEl = document.getElementById('text');
    const bar = document.getElementById('text-meta-bar');
    const countEl = document.getElementById('char-count');
    if (!textEl || !countEl) return;

    const { maxChars } = getLimits();
    const len = textEl.value.trim().length;
    // Rough speech speed estimate (~4.5 CJK chars/sec)
    const estSeconds = Math.ceil(len / 4.5);
    countEl.textContent = `${len} / ${maxChars} · ~${formatDuration(estSeconds)}`;
    bar.classList.toggle('is-over-limit', len > maxChars);
}

function insertQuickTag(tag) {
    const textarea = document.getElementById('text');
    const start = textarea.selectionStart || textarea.value.length;
    const end = textarea.selectionEnd || textarea.value.length;
    textarea.value = textarea.value.slice(0, start) + tag + textarea.value.slice(end);
    textarea.focus();
    textarea.selectionStart = textarea.selectionEnd = start + tag.length;
    updateCharCount();
}

function insertDialogueSample() {
    const textarea = document.getElementById('text');
    textarea.value = getCurrentLang() === 'en'
        ? '[xiaoxiao] Welcome to MOML Voice! [pause:0.8s]\n[yunxi] You can mix multiple speakers and pauses effortlessly.'
        : '[晓晓] 欢迎使用免费在线语音工作台！[停顿0.8s]\n[云希] 现在支持多角色对话和自定义停顿，快来试试吧。';
    updateCharCount();
}

/* ==========================================================================
   Synchronized Subtitle Preview (Zero Server Cost)
   ========================================================================== */
function parseSrtTime(ts) {
    const parts = ts.trim().split(':');
    if (parts.length !== 3) return 0;
    const [sec, ms] = parts[2].split(',');
    return parseInt(parts[0], 10) * 3600 + parseInt(parts[1], 10) * 60 + parseInt(sec, 10) + parseInt(ms || '0', 10) / 1000;
}

function parseSrt(srtText) {
    if (!srtText) return [];
    const cues = [];
    const blocks = srtText.trim().split(/\r?\n\r?\n+/);
    blocks.forEach((block) => {
        const lines = block.split(/\r?\n/).filter((l) => l.trim());
        if (lines.length < 3 || !lines[1].includes('-->')) return;
        const [startStr, endStr] = lines[1].split('-->');
        cues.push({
            start: parseSrtTime(startStr),
            end: parseSrtTime(endStr),
            text: lines.slice(2).join(' ')
        });
    });
    return cues;
}

function renderSyncedSubtitles(srtText) {
    const box = document.getElementById('subtitle-sync-box');
    activeSubtitleCues = parseSrt(srtText);
    if (activeSubtitleCues.length === 0) {
        box.style.display = 'none';
        box.innerHTML = '';
        return;
    }
    box.innerHTML = '';
    activeSubtitleCues.forEach((cue, idx) => {
        const div = document.createElement('div');
        div.className = 'subtitle-cue';
        div.dataset.index = String(idx);
        div.textContent = cue.text;
        div.addEventListener('click', () => {
            const audio = document.getElementById('audio-output');
            audio.currentTime = cue.start;
            audio.play().catch(() => {});
        });
        box.appendChild(div);
    });
    box.style.display = 'block';
}

function highlightCurrentSubtitle() {
    if (activeSubtitleCues.length === 0) return;
    const audio = document.getElementById('audio-output');
    const box = document.getElementById('subtitle-sync-box');
    const now = audio.currentTime;
    const nodes = box.querySelectorAll('.subtitle-cue');
    activeSubtitleCues.forEach((cue, idx) => {
        const isActive = now >= cue.start && now <= cue.end + 0.1;
        const el = nodes[idx];
        if (!el) return;
        if (isActive && !el.classList.contains('is-active')) {
            el.classList.add('is-active');
            el.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
        } else if (!isActive) {
            el.classList.remove('is-active');
        }
    });
}

/* ==========================================================================
   Browser-Local History (Zero Server Storage)
   ========================================================================== */
function getLocalHistory() {
    try {
        return JSON.parse(localStorage.getItem(HISTORY_KEY) || '[]');
    } catch (_e) {
        return [];
    }
}

function saveToLocalHistory(entry) {
    const list = getLocalHistory();
    list.unshift(entry);
    localStorage.setItem(HISTORY_KEY, JSON.stringify(list.slice(0, MAX_HISTORY_ITEMS)));
    renderLocalHistory();
}

function renderLocalHistory() {
    const container = document.getElementById('history-list');
    if (!container) return;
    const list = getLocalHistory();
    if (list.length === 0) {
        container.innerHTML = `<div class="text-muted small">${t('historyEmpty')}</div>`;
        return;
    }
    container.innerHTML = '';
    list.forEach((item, idx) => {
        const row = document.createElement('div');
        row.className = 'history-item';

        const main = document.createElement('div');
        main.className = 'history-item-main';
        const txt = document.createElement('div');
        txt.className = 'history-item-text';
        txt.textContent = item.text;
        const meta = document.createElement('div');
        meta.className = 'history-item-meta';
        meta.textContent = `${item.voiceLabel || item.voice} · ${item.rate} · ${item.time}`;
        main.appendChild(txt);
        main.appendChild(meta);

        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'btn btn-outline btn-sm';
        btn.textContent = t('btnReuse');
        btn.addEventListener('click', () => reuseHistoryItem(idx));

        row.appendChild(main);
        row.appendChild(btn);
        container.appendChild(row);
    });
}

function reuseHistoryItem(idx) {
    const item = getLocalHistory()[idx];
    if (!item) return;
    document.getElementById('text').value = item.text;
    if (item.fileName) document.getElementById('file_name').value = item.fileName;
    const voiceSelect = document.getElementById('voice');
    if ([...voiceSelect.options].some((o) => o.value === item.voice)) {
        voiceSelect.value = item.voice;
    }
    updateCharCount();
    document.getElementById('text').focus();
}

function clearLocalHistory() {
    localStorage.removeItem(HISTORY_KEY);
    renderLocalHistory();
}

function dismissPrivacyNotice() {
    const el = document.getElementById('privacy-notice');
    if (el) el.style.display = 'none';
    sessionStorage.setItem('moml_privacy_notice_dismissed', '1');
}

/* ==========================================================================
   DOM Init
   ========================================================================== */
document.addEventListener('DOMContentLoaded', function () {
    if (sessionStorage.getItem('moml_privacy_notice_dismissed') === '1') {
        const noticeEl = document.getElementById('privacy-notice');
        if (noticeEl) noticeEl.style.display = 'none';
    }
    const themeBtn = document.getElementById('theme-toggle');
    const langBtn = document.getElementById('lang-toggle');

    if (localStorage.getItem('theme') === 'dark-mode') {
        enableDarkMode();
    } else {
        disableDarkMode();
    }

    themeBtn.addEventListener('click', function () {
        if (document.body.classList.contains('dark-mode')) {
            disableDarkMode();
        } else {
            enableDarkMode();
        }
    });

    langBtn.addEventListener('click', function () {
        const newLang = getCurrentLang() === 'zh' ? 'en' : 'zh';
        localStorage.setItem('language', newLang);
        updateLanguage(newLang);
    });

    // TXT file upload -> load directly into textarea for instant preview/editing
    const txtInput = document.getElementById('text_file');
    txtInput.addEventListener('change', function () {
        if (this.files && this.files.length > 0) {
            const file = this.files[0];
            const reader = new FileReader();
            reader.onload = (e) => {
                document.getElementById('text').value = e.target.result || '';
                const baseName = file.name.replace(/\.txt$/i, '');
                if (baseName && !document.getElementById('file_name').value.trim()) {
                    document.getElementById('file_name').value = baseName;
                }
                updateCharCount();
                txtInput.value = '';
            };
            reader.readAsText(file, 'utf-8');
        }
    });

    document.getElementById('text').addEventListener('input', updateCharCount);
    document.getElementById('voice-locale-filter').addEventListener('change', renderVoiceOptions);
    document.getElementById('voice-search').addEventListener('input', renderVoiceOptions);
    document.getElementById('voice').addEventListener('change', () => syncSlidersToInputs(true));

    ['rate-range', 'pitch-range', 'volume-range'].forEach((id) => {
        document.getElementById(id).addEventListener('input', () => syncSlidersToInputs(true));
    });

    document.getElementById('audio-output').addEventListener('timeupdate', highlightCurrentSubtitle);

    const audioInput = document.getElementById('audio_file');
    const fileInfo = document.getElementById('file-info');
    const sttFilename = document.getElementById('stt-filename');
    audioInput.addEventListener('change', function () {
        recordedBlob = null;
        if (this.files && this.files.length > 0) {
            fileInfo.classList.remove('d-none');
            sttFilename.textContent = this.files[0].name;
        } else {
            fileInfo.classList.add('d-none');
        }
    });

    restorePrefs();
    updateLanguage(getCurrentLang());
    loadDynamicVoices();
});

/* ==========================================================================
   Console, Downloads & Audio Player
   ========================================================================== */
function showConsole(message) {
    const consoleDiv = document.getElementById('console');
    new bootstrap.Collapse(document.getElementById('console-section'), { toggle: false }).show();
    const consoleToggle = document.querySelector('.console-toggle');
    if (consoleToggle) consoleToggle.setAttribute('aria-expanded', 'true');
    consoleDiv.innerText = message;
    return consoleDiv;
}

function enableDownload(link, href, filename) {
    const toolbar = document.getElementById('download-toolbar');
    link.href = href;
    link.download = filename;
    link.classList.remove('disabled');
    link.removeAttribute('aria-disabled');
    if (toolbar && link.id === 'download-link') toolbar.classList.add('is-ready');
}

function disableDownload(link) {
    const toolbar = document.getElementById('download-toolbar');
    link.href = '#';
    link.removeAttribute('download');
    link.classList.add('disabled');
    link.setAttribute('aria-disabled', 'true');
    if (toolbar && link.id === 'download-link') toolbar.classList.remove('is-ready');
}

function formatDuration(seconds) {
    if (!Number.isFinite(seconds) || seconds < 0) return '00:00';
    const totalSeconds = Math.floor(seconds);
    const minutes = Math.floor(totalSeconds / 60).toString().padStart(2, '0');
    const rest = (totalSeconds % 60).toString().padStart(2, '0');
    return `${minutes}:${rest}`;
}

function showAudioPlayer(playUrl, fileName) {
    const audioPlayer = document.getElementById('audio-player');
    const audioOutput = document.getElementById('audio-output');
    const audioFilename = document.getElementById('audio-filename');
    const audioDuration = document.getElementById('audio-duration');
    const playbackUrl = `${playUrl}${playUrl.includes('?') ? '&' : '?'}t=${Date.now()}`;

    audioFilename.textContent = fileName;
    audioDuration.textContent = '00:00';
    audioOutput.src = playbackUrl;
    audioPlayer.style.display = 'block';

    audioOutput.addEventListener('loadedmetadata', function updateDuration() {
        audioDuration.textContent = formatDuration(audioOutput.duration);
        audioOutput.removeEventListener('loadedmetadata', updateDuration);
    });
}

function closeAudioPlayer() {
    const audioPlayer = document.getElementById('audio-player');
    const audioOutput = document.getElementById('audio-output');
    audioOutput.pause();
    audioPlayer.style.display = 'none';
}

/* ==========================================================================
   TTS Form Submit
   ========================================================================== */
function submitForm(event) {
    event.preventDefault();
    const { maxChars } = getLimits();
    const textVal = document.getElementById('text').value.trim();
    if (textVal.length > maxChars) {
        showConsole(`${t('textTooLong')} (${textVal.length} / ${maxChars})`);
        return;
    }

    const submitBtn = document.getElementById('btn-generate');
    const btnSpan = submitBtn.querySelector('span');
    const formData = new FormData(event.target);
    const outputFormat = formData.get('output_format') || 'mp3';
    const fileName = (formData.get('file_name') || '').trim() || 'test';
    const voiceSelect = document.getElementById('voice');
    const voiceLabel = voiceSelect.options[voiceSelect.selectedIndex]?.textContent || voiceSelect.value;

    const consoleDiv = showConsole(t('processingTTS'));
    submitBtn.disabled = true;
    btnSpan.textContent = t('btnGenerating');

    document.getElementById('audio-player').style.display = 'none';
    renderSyncedSubtitles('');
    disableDownload(document.getElementById('download-link'));
    disableDownload(document.getElementById('subtitle-link'));
    document.getElementById('subtitle-link').style.display = 'none';

    fetch('/', {
        method: 'POST',
        body: formData
    })
        .then((response) => response.json())
        .then((data) => {
            consoleDiv.innerText = data.console || data.message || '';
            if (data.result === 'success') {
                const downloadLink = document.getElementById('download-link');
                const subtitleLink = document.getElementById('subtitle-link');
                const downloadName = data.download_name || `${fileName}.${outputFormat}`;

                showAudioPlayer(data.play_url || data.file_url, downloadName);
                enableDownload(downloadLink, data.file_url, downloadName);

                if (data.srt_url) {
                    subtitleLink.style.display = 'inline-flex';
                    enableDownload(subtitleLink, data.srt_url, `${fileName}.srt`);
                    renderSyncedSubtitles(data.srt_content || '');
                } else {
                    subtitleLink.style.display = 'none';
                    disableDownload(subtitleLink);
                }

                if (textVal) {
                    saveToLocalHistory({
                        text: textVal,
                        fileName,
                        voice: voiceSelect.value,
                        voiceLabel,
                        rate: formData.get('rate') || '+0%',
                        time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
                    });
                }
            } else {
                disableDownload(document.getElementById('download-link'));
                consoleDiv.innerText = data.message || data.console || 'Error';
            }
        })
        .catch((error) => {
            consoleDiv.innerText = `Error: ${error.message}`;
        })
        .finally(() => {
            submitBtn.disabled = false;
            btnSpan.textContent = t('btnGenerate');
        });
}

function playCurrentAudio() {
    const audioOutput = document.getElementById('audio-output');
    if (!audioOutput.src) {
        showConsole(t('noAudio'));
        return;
    }
    document.getElementById('audio-player').style.display = 'block';
    audioOutput.play();
}

/* ==========================================================================
   STT: Microphone Recording + Upload + Copy / SRT / Send to TTS
   ========================================================================== */
async function toggleMicRecording() {
    const btn = document.getElementById('btn-record');
    const icon = document.getElementById('record-icon');
    const btnText = document.getElementById('record-btn-text');
    const statusEl = document.getElementById('record-status');

    if (mediaRecorder && mediaRecorder.state === 'recording') {
        mediaRecorder.stop();
        return;
    }

    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia || typeof MediaRecorder === 'undefined') {
        statusEl.textContent = t('recordUnsupported');
        return;
    }

    try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        recordedChunks = [];
        recordedBlob = null;
        mediaRecorder = new MediaRecorder(stream);

        mediaRecorder.ondataavailable = (e) => {
            if (e.data && e.data.size > 0) recordedChunks.push(e.data);
        };

        mediaRecorder.onstop = () => {
            clearInterval(recordTimer);
            stream.getTracks().forEach((tr) => tr.stop());
            btn.classList.remove('btn-recording');
            icon.className = 'fas fa-microphone me-1';
            btnText.textContent = t('btnRecord');

            const mimeType = mediaRecorder.mimeType || 'audio/webm';
            recordedBlob = new Blob(recordedChunks, { type: mimeType });
            const ext = mimeType.includes('ogg') ? 'ogg' : 'webm';
            document.getElementById('audio_file').value = '';
            document.getElementById('file-info').classList.remove('d-none');
            document.getElementById('stt-filename').textContent = `mic_recording.${ext}`;
            statusEl.textContent = t('recordReady');
        };

        mediaRecorder.start();
        recordStartAt = Date.now();
        btn.classList.add('btn-recording');
        icon.className = 'fas fa-stop me-1';
        btnText.textContent = t('btnStopRecord');
        statusEl.textContent = `${t('recordActive')} 00:00`;
        recordTimer = setInterval(() => {
            const sec = (Date.now() - recordStartAt) / 1000;
            statusEl.textContent = `${t('recordActive')} ${formatDuration(sec)}`;
        }, 500);
    } catch (err) {
        statusEl.textContent = `${t('recordUnsupported')} (${err.message})`;
    }
}

function validateAudioFile(file) {
    const validExtensions = ['.wav', '.mp3', '.m4a', '.ogg', '.webm', '.flac'];
    const fileName = file.name.toLowerCase();
    return validExtensions.some((ext) => fileName.endsWith(ext));
}

function submitSTT(event) {
    event.preventDefault();
    const audioInput = document.getElementById('audio_file');
    const fileError = document.getElementById('file-error');
    const { maxUploadMb } = getLimits();
    const maxBytes = maxUploadMb * 1024 * 1024;

    const formData = new FormData();
    if (recordedBlob) {
        if (recordedBlob.size > maxBytes) {
            fileError.textContent = `${t('fileTooLarge')} (≤ ${maxUploadMb}MB)`;
            fileError.style.display = 'block';
            return;
        }
        const ext = (recordedBlob.type || '').includes('ogg') ? 'ogg' : 'webm';
        formData.append('audio_file', recordedBlob, `mic_recording.${ext}`);
    } else if (audioInput.files && audioInput.files.length > 0) {
        const file = audioInput.files[0];
        if (!validateAudioFile(file)) {
            fileError.textContent = t('unsupportedFormat');
            fileError.style.display = 'block';
            return;
        }
        if (file.size > maxBytes) {
            fileError.textContent = `${t('fileTooLarge')} (≤ ${maxUploadMb}MB)`;
            fileError.style.display = 'block';
            return;
        }
        formData.append('audio_file', file);
    } else {
        fileError.textContent = t('uploadRequired');
        fileError.style.display = 'block';
        return;
    }

    fileError.style.display = 'none';
    const convertBtn = document.getElementById('btn-convert');
    const btnSpan = convertBtn.querySelector('span');
    convertBtn.disabled = true;
    btnSpan.textContent = t('btnConverting');

    const consoleDiv = showConsole(t('transcribing'));
    document.getElementById('stt-result').style.display = 'none';

    fetch('/stt', {
        method: 'POST',
        body: formData
    })
        .then((response) => response.json())
        .then((data) => {
            consoleDiv.innerText = data.console || data.message || '';
            if (data.result === 'success') {
                const sttDownloadLink = document.getElementById('stt-download-link');
                const sttSrtLink = document.getElementById('stt-srt-download-link');
                const textBlob = new Blob([data.transcription], { type: 'text/plain;charset=utf-8' });

                if (sttDownloadUrl) URL.revokeObjectURL(sttDownloadUrl);
                sttDownloadUrl = URL.createObjectURL(textBlob);

                document.getElementById('stt-result').style.display = 'block';
                document.getElementById('stt-output').value = data.transcription;
                sttDownloadLink.href = sttDownloadUrl;
                sttDownloadLink.download = 'transcription.txt';

                if (data.srt_content) {
                    if (sttSrtDownloadUrl) URL.revokeObjectURL(sttSrtDownloadUrl);
                    const srtBlob = new Blob([data.srt_content], { type: 'text/plain;charset=utf-8' });
                    sttSrtDownloadUrl = URL.createObjectURL(srtBlob);
                    sttSrtLink.href = sttSrtDownloadUrl;
                    sttSrtLink.download = 'transcription.srt';
                    sttSrtLink.style.display = 'inline-flex';
                } else {
                    sttSrtLink.style.display = 'none';
                }
            } else {
                consoleDiv.innerText = `Error: ${data.message}`;
            }
        })
        .catch((error) => {
            consoleDiv.innerText = `Error: ${error.message}`;
        })
        .finally(() => {
            convertBtn.disabled = false;
            btnSpan.textContent = t('btnConvert');
        });
}

function copySTTText() {
    const text = document.getElementById('stt-output').value;
    if (!text) return;
    navigator.clipboard.writeText(text).then(() => {
        const span = document.querySelector('#btn-copy-stt span');
        span.textContent = t('btnCopied');
        setTimeout(() => { span.textContent = t('btnCopy'); }, 1500);
    }).catch(() => {});
}

function sendSTTToTTS() {
    const text = document.getElementById('stt-output').value.trim();
    if (!text) return;
    document.getElementById('text').value = text;
    updateCharCount();
    const ttsTab = document.getElementById('pills-tts-tab');
    if (ttsTab) ttsTab.click();
    document.getElementById('text').focus();
}

function clearSTTForm() {
    recordedBlob = null;
    document.getElementById('stt-form').reset();
    document.getElementById('stt-result').style.display = 'none';
    document.getElementById('file-info').classList.add('d-none');
    document.getElementById('file-error').style.display = 'none';
    document.getElementById('record-status').textContent = t('recordIdle');
    document.getElementById('console').innerText = t('ready');

    if (sttDownloadUrl) {
        URL.revokeObjectURL(sttDownloadUrl);
        sttDownloadUrl = null;
    }
    if (sttSrtDownloadUrl) {
        URL.revokeObjectURL(sttSrtDownloadUrl);
        sttSrtDownloadUrl = null;
    }
}
