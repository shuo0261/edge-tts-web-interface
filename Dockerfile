# 使用官方 Python 3.9 轻量镜像，适合 2H2G 低配服务器部署
FROM python:3.9-slim

WORKDIR /app

# 安装 FFmpeg（精简缓存）
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

COPY . /app

RUN mkdir -p /app/tts /app/tts/samples /app/uploads

# 2H2G 推荐配置（可通过 docker run -e 覆盖）
ENV MAX_TTS_CHARS=3000 \
    MAX_UPLOAD_MB=10 \
    MAX_STT_SECONDS=300 \
    FILE_TTL_SECONDS=1800 \
    RATE_LIMIT_PER_MIN=20 \
    STT_MAX_CONCURRENCY=1 \
    TTS_MAX_CONCURRENCY=4

EXPOSE 2024

# 单 worker + 4 线程：确保 Vosk 模型全局只加载一份（内存稳定在 ~300MB），同时支持多并发 TTS
CMD ["gunicorn", "-w", "1", "--threads", "4", "-b", "0.0.0.0:2024", "--timeout", "120", "app:app"]
