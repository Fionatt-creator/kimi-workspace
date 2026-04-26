# VoiceCraft Pro - 一键部署指南 (开源版)

基于 **Fish Speech** + **FunASR (SenseVoice)** 的完全开源配音工作站，无需任何外部 API Key。

## 架构

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Frontend      │────▶│    Backend      │────▶│  Fish Speech    │
│   (Nginx)       │     │   (FastAPI)     │     │   (TTS 推理)    │
│   Port: 3000    │     │   Port: 8000    │     │   Port: 7860    │
└─────────────────┘     └─────────────────┘     └─────────────────┘
                                │
                                ▼
                        ┌─────────────────┐
                        │  FunASR         │
                        │  (SenseVoice)   │
                        │  本地 ASR 推理    │
                        └─────────────────┘
```

## 前置要求

- Docker + Docker Compose
- 至少 **8GB 内存**（CPU 模式）
- 磁盘空间 **10GB+**（模型下载）

## 一键启动

```bash
# 1. 进入项目目录
cd voicecraft-pro

# 2. 复制环境变量模板
cp .env.example .env

# 3. 启动所有服务（首次启动需要下载模型，约 5-10 分钟）
docker compose up -d

# 4. 查看服务状态
docker compose ps
docker compose logs -f
```

## 服务地址

| 服务 | 地址 | 说明 |
|---|---|---|
| 前端界面 | http://localhost:3000 | VoiceCraft Pro 工作台 |
| Backend API | http://localhost:8000 | FastAPI 文档: /docs |
| Fish Speech | http://localhost:7860 | TTS 推理服务 |

## 首次启动说明

### 模型下载

首次启动时会自动下载以下模型：

| 模型 | 大小 | 用途 | 下载来源 |
|---|---|---|---|
| Fish Speech v1.5 | ~2-3GB | 语音合成 (TTS) | 自动从 HuggingFace |
| SenseVoiceSmall | ~1GB | 语音识别 (ASR) | 自动从 ModelScope |

下载完成后服务才会启动，请耐心等待。

### 检查状态

```bash
# 查看 Fish Speech 是否就绪
curl http://localhost:7860/

# 查看 Backend 健康状态
curl http://localhost:8000/api/v1/health
```

## 使用指南

### 1. 创建工程

打开 http://localhost:3000，点击"导入文稿"粘贴你的剧本。

### 2. 声音克隆 (Fish Speech)

Fish Speech 使用**参考音频克隆**方式：

1. 准备一段目标人物的音频（10-30秒，wav/mp3 格式）
2. 在角色面板中，角色绑定处输入参考音频的特征描述
3. 或者使用 `/api/v1/tts/clone` 接口上传参考音频直接生成

**注意**: Fish Speech 本身不提供预置音色商店，所有声音都需要通过参考音频克隆。

### 3. 生成配音

绑定声音后，选中句子按 `R` 键或点击重新生成按钮即可生成配音。

### 4. 语音识别 (字幕)

上传音频文件后，系统会自动使用 FunASR SenseVoice 进行语音识别并生成字幕。

## 配置调整

编辑 `.env` 文件：

```bash
# 使用 GPU 加速（需要 NVIDIA Docker 支持）
ASR_DEVICE=cuda:0
CUDA_VISIBLE_DEVICES=0

# 使用更高精度的 ASR 模型（需要更多内存）
ASR_MODEL=iic/SenseVoiceLarge
```

## GPU 加速 (可选)

如需使用 GPU：

```bash
# 1. 安装 NVIDIA Container Toolkit
# https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/install-guide.html

# 2. 修改 docker-compose.yml，为 fish-speech 和 backend 添加 GPU
# 已在 docker-compose.yml 中预留 CUDA_VISIBLE_DEVICES 环境变量

# 3. 重新启动
docker compose up -d
```

## 常见问题

### Q: 启动很慢？
A: 首次启动需要下载模型（约 3-4GB），请耐心等待。可以查看日志了解进度：
```bash
docker compose logs -f fish-speech
docker compose logs -f backend
```

### Q: Fish Speech 容器启动失败？
A: 检查内存是否充足（建议 8GB+）。如果内存不足，可以尝试：
```bash
# 关闭其他服务，只保留 backend（此时 TTS 功能不可用）
docker compose up -d backend frontend
```

### Q: ASR 识别效果不好？
A: SenseVoiceSmall 对中文效果很好。如需更高精度，可在 `.env` 中切换为 `iic/SenseVoiceLarge`。

### Q: 如何更新模型？
A: 删除模型卷后重新启动：
```bash
docker compose down
docker volume rm voicecraft-pro_fish-speech-models
docker compose up -d
```

## 停止服务

```bash
# 停止所有服务
docker compose down

# 停止并删除数据卷（注意：工程数据会丢失）
docker compose down -v
```

## 技术栈

| 组件 | 技术 | 版本 |
|---|---|---|
| 前端 | React + Vite + Tailwind | 18.x |
| 后端 | FastAPI + Uvicorn | 0.109 |
| ASR | FunASR (SenseVoice) | 1.1.12 |
| TTS | Fish Speech | 1.5.0 |
| 容器 | Docker + Docker Compose | 3.8 |

## 升级日志

### v2.0.0 (开源版)
- 替换 ElevenLabs API → Fish Speech 本地部署
- 替换 OpenAI Whisper API → FunASR SenseVoice 本地推理
- 完全移除外部 API Key 依赖
- 新增 Docker Compose 一键部署
- 支持声音克隆（零样本）
