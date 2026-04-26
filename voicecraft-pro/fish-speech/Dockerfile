FROM python:3.10-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    git \
    libsndfile1 \
    ffmpeg \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 安装 Fish Speech
# 注意：首次启动会自动下载模型（约 2-4GB）
RUN pip install --no-cache-dir fish-speech==1.5.0

# 创建模型和数据目录
RUN mkdir -p /app/models /app/data

EXPOSE 7860

# 启动 API server
# 首次启动会自动下载模型，可能需要几分钟
CMD ["python", "-m", "fish_speech.tools.api_server", "--listen", "0.0.0.0", "--port", "7860"]
