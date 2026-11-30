# Edge TTS Web Interface (MOML Voice)

**[中文](README.md)** | **[English](README.en.md)** | **[在线体验](https://tts.lp0.cc)**

---

这是一个基于 Flask 的免费开源在线语音工作台，使用 Microsoft Edge 文本转语音（TTS）与本地离线 Vosk 语音转文字（STT），面向 **2H2G 低配服务器** 做了内存、并发与磁盘专项优化，开箱即用、零外部 CDN 依赖。

## 数据与隐私说明

- **短暂存储与自动清理**：
  - 本项目**不使用数据库**，不会持久化保存您输入的任何文本或历史记录（Web 端的历史记录仅保存在您自己的浏览器 `localStorage` 中）。
  - 通过 TTS 生成的音频和字幕文件会短暂保存在**服务器临时目录**中，后台定时任务每 5 分钟巡检一次，默认 **30 分钟后自动彻底删除**（可通过 `FILE_TTL_SECONDS` 环境变量调整）。
  - 通过 STT 上传或录制的音频在转写完成后会**立即删除**，定时任务同时作为兜底清理。
- **为什么需要短暂保存？**
  1. **支持网页在线播放与拖动进度**：浏览器 `<audio>` 标签播放和二次点击下载音频/字幕都需要通过临时链接读取生成好的文件；
  2. **多用户隔离**：不同访问者的生成任务使用独立 UUID 命名，避免并发访问时互相覆盖；
  3. **控制服务器磁盘占用与保护隐私**：在 2H2G 小硬盘服务器上既保证当下能正常试听下载，又能及时释放空间、减少数据留存。
- **隐私建议**：如果您对文本或音频数据的隐私性有更高要求，或存在任何顾虑，欢迎直接前往本 [GitHub 仓库](https://github.com/shuo0261/edge-tts-web-interface) 自行本地运行或私有化部署（支持一键 Docker Compose）。

## 功能

- **文本转语音（TTS）**：
  - 直接调用 `edge-tts` Python 异步 API，无子进程开销；内置 17 个精选常用音色，联网后自动后台拉取 **300+ 免费神经语音**，支持按语种筛选、关键词搜索与在线试听
  - 支持**多角色对话与自定义停顿**（如 `[晓晓] 你好 [停顿1s]` / `[云希] 大家好`），基于 FFmpeg 无损流拷贝拼接，几乎零 CPU 消耗
  - 可视化滑块调节语速、音调、音量，自动保存个人偏好与浏览器本地历史记录（不占服务器空间）
  - 支持导入 `.txt` 实时回显编辑、实时字数统计与预计时长
  - 支持输出 MP3 / WAV，可选生成并在播放器下方**音画同步高亮预览**的 SRT 字幕
  - 支持 `/api/tts` 及 **OpenAI 兼容接口 `/v1/audio/speech`**（支持可选 `API_TOKEN` 鉴权）

- **语音转文本（STT）**：
  - 支持上传 WAV、MP3、M4A、OGG、WEBM、FLAC 音频，以及**浏览器麦克风直接录音转写**（公网域名下需配置 HTTPS）
  - Vosk 模型全局单例加载 + 并发信号量保护，稳定运行于 2H2G 服务器
  - 自动生成词级时间戳 SRT 字幕，支持直接编辑、一键复制、下载 TXT/SRT，以及**一键发送到配音**

- **2H2G 网站部署与稳健性**：
  - 多用户 UUID 文件隔离 + 后台定时自动清理过期文件（默认保留 30 分钟）
  - 内置单 IP 频控、字数上限、上传体积与转写时长上限
  - 提供 `docker-compose.yml`（Gunicorn 单 Worker 4 线程 + 内存限制）与 `/health` 健康检查接口

- **界面功能**：
  - 零外部 CDN 依赖，支持中英文切换与深色模式

---

## 安装与运行

### 前置要求

- **FFmpeg**：用于音频处理和格式转换。本地运行时代码会自动检测并尝试安装；Docker 镜像已内置。
- **Vosk 中文离线模型**：用于 STT 功能。下载 `vosk-model-small-cn-0.22.zip` 并解压到项目根目录下的 `vosk-model-small-cn-0.22` 文件夹（若未放置，TTS 仍可正常使用）：
  - 下载地址：`https://alphacephei.com/vosk/models/vosk-model-small-cn-0.22.zip`

### 本地运行

```sh
git clone https://github.com/shuo0261/edge-tts-web-interface.git
cd edge-tts-web-interface
pip install -r requirements.txt --no-cache-dir
python app.py
```

启动后访问 `http://127.0.0.1:2024`。

### Docker Compose 部署（推荐，专为 2H2G 优化）

1. 克隆项目并将 `vosk-model-small-cn-0.22` 解压到项目根目录。
2. 按需修改 [docker-compose.yml](docker-compose.yml) 中的环境变量（例如设置 `API_TOKEN` 或调整端口映射）。
3. 一键构建并启动：
   ```sh
   docker compose up -d --build
   ```
4. 查看运行状态与健康检查：
   ```sh
   docker compose ps
   curl http://127.0.0.1:2024/health
   ```

> **说明**：[docker-compose.yml](docker-compose.yml) 默认将端口绑定在 `127.0.0.1:2024`（配合 Nginx/Caddy 反代更安全），并限制容器内存上限为 `1500m`、Gunicorn 采用单 Worker + 4 线程（确保 Vosk 模型只占一份内存）。如需直接用 `IP:2024` 访问，可将端口改为 `"2024:2024"`。

### 反向代理与 HTTPS 配置模板

> 浏览器麦克风录音（`MediaRecorder`）在非 `localhost` 环境下**强制要求 HTTPS**，建议搭配 Caddy（自动申请证书）或 Nginx 使用。

#### 方案一：Caddy（推荐，自动申请并续期 HTTPS 证书）

安装 Caddy 后，编辑 `/etc/caddy/Caddyfile`：

```caddyfile
voice.example.com {
    encode gzip zstd
    reverse_proxy 127.0.0.1:2024 {
        header_up X-Forwarded-For {remote_host}
        header_up X-Forwarded-Proto {scheme}
    }
}
```

重载生效：`sudo systemctl reload caddy`。

#### 方案二：Nginx

编辑 `/etc/nginx/conf.d/edge-tts.conf`（证书可用 Certbot / acme.sh 签发）：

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

    # 需略大于 MAX_UPLOAD_MB（默认 10MB）
    client_max_body_size 12m;

    location / {
        proxy_pass http://127.0.0.1:2024;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # 避免长文本合成或音频转写超时
        proxy_connect_timeout 30s;
        proxy_read_timeout 120s;
        proxy_send_timeout 120s;
    }
}
```

测试并重载：`sudo nginx -t && sudo systemctl reload nginx`。

---

## 环境变量配置（2H2G 调优）

| 变量名 | 默认值 | 说明 |
|---|---|---|
| `MAX_TTS_CHARS` | `3000` | 单次 TTS 最大字符数 |
| `MAX_UPLOAD_MB` | `10` | STT 上传文件最大体积（MB） |
| `MAX_STT_SECONDS` | `300` | STT 单次转写最大音频时长（秒） |
| `MAX_SCRIPT_SEGMENTS` | `30` | 多角色/停顿脚本单次最大片段数 |
| `FILE_TTL_SECONDS` | `1800` | 临时音频/字幕保留时长（秒），过期自动清理 |
| `RATE_LIMIT_PER_MIN` | `20` | 单 IP 每分钟最大请求次数（`0` 表示关闭） |
| `STT_MAX_CONCURRENCY` | `1` | STT 最大并发数（2H2G 建议保持 `1` 防 OOM） |
| `TTS_MAX_CONCURRENCY` | `4` | TTS 最大并发数 |
| `API_TOKEN` | 空 | 为空时不鉴权；设置后 `/v1/audio/speech` 需携带 Bearer Token |

---

## 使用说明

### 多角色对话与停顿语法

在文本框中使用 `[音色名]` 和 `[停顿Xs]` / `[pause:Xs]` 即可自动分段合成并无损拼接：

```text
[晓晓] 欢迎使用免费在线语音工作台！[停顿0.8s]
[云希] 现在支持多角色对话和自定义停顿，快来试试吧。
```

### API 接口

#### 1. `POST /api/tts` - 文本转语音
```json
{
    "text": "你好，世界",
    "file_name": "test",
    "voice": "xiaoxiao",
    "output_format": "mp3",
    "rate": "+0%",
    "pitch": "+0Hz",
    "volume": "+0%",
    "generate_subtitles": true
}
```
- `voice` 支持下方 17 个精选简写 ID、中文别名（如 `晓晓`）以及任意 Edge 官方 `ShortName`（如 `zh-CN-XiaoxiaoNeural`、`en-US-JennyNeural`）。

#### 2. `POST /v1/audio/speech` - OpenAI 兼容文本转语音
- 若设置了 `API_TOKEN`，需携带请求头 `Authorization: Bearer <API_TOKEN>`。
```json
{
    "model": "tts-1",
    "input": "你好，这是免费的 Edge TTS 服务",
    "voice": "alloy",
    "response_format": "mp3",
    "speed": 1.0
}
```
- `voice` 同时兼容 OpenAI 音色别名（`alloy`/`echo`/`fable`/`onyx`/`nova`/`shimmer`）和任意 Edge 音色。

#### 3. `POST /stt` - 语音转文本
- `multipart/form-data`，字段名 `audio_file`，支持 `wav / mp3 / m4a / ogg / webm / flac`。
- 返回 `transcription`（文本）及 `srt_content`（词级时间戳 SRT 字幕）。

#### 4. `GET /api/voices` & `GET /health`
- `/api/voices`：获取完整可用 Edge 音色列表（本地缓存 24 小时）。
- `/health`：返回服务状态、FFmpeg/Vosk 就绪状态及当前限额配置。

### 内置精选音色列表（页面可切换查看 300+ 全部音色）

| ID | 语音名称 | 语言 |
|---|---|---|
| xiaoxiao | zh-CN-XiaoxiaoNeural | 中文（普通话 · 女） |
| xiaoyi | zh-CN-XiaoyiNeural | 中文（普通话 · 女） |
| yunjian | zh-CN-YunjianNeural | 中文（普通话 · 男） |
| yunxi | zh-CN-YunxiNeural | 中文（普通话 · 男） |
| yunxia | zh-CN-YunxiaNeural | 中文（普通话 · 男） |
| yunyang | zh-CN-YunyangNeural | 中文（普通话 · 男） |
| xiaobei | zh-CN-liaoning-XiaobeiNeural | 中文（辽宁方言 · 女） |
| xiaoni | zh-CN-shaanxi-XiaoniNeural | 中文（陕西方言 · 女） |
| hiugaai | zh-HK-HiuGaaiNeural | 中文（粤语 · 女） |
| hiumaan | zh-HK-HiuMaanNeural | 中文（粤语 · 女） |
| wanlung | zh-HK-WanLungNeural | 中文（粤语 · 男） |
| hsiaochen | zh-TW-HsiaoChenNeural | 中文（台湾 · 女） |
| hsioayu | zh-TW-HsiaoYuNeural | 中文（台湾 · 女） |
| yunjhe | zh-TW-YunJheNeural | 中文（台湾 · 男） |
| amy | en-US-AriaNeural | 英文（美国 · 女） |
| nanami | ja-JP-NanamiNeural | 日文（女） |
| luna | es-ES-ElviraNeural | 西班牙语（女） |

---

## 贡献与许可

欢迎提交 Issue 和 Pull Request。此项目采用 MIT 许可证，详情请见 [LICENSE](LICENSE)。
