import os
from pathlib import Path

# ==================== 基础路径 ====================
BASE_DIR = Path(__file__).parent.resolve()
DATA_DIR = BASE_DIR / "data"
AUDIO_DIR = DATA_DIR / "audio"
PROJECT_DIR = DATA_DIR / "projects"

# 确保目录存在
for d in [AUDIO_DIR / "tts", AUDIO_DIR / "upload", AUDIO_DIR / "temp", PROJECT_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ==================== Fish Speech TTS 配置 ====================
FISH_SPEECH_URL = os.getenv("FISH_SPEECH_URL", "http://fish-speech:7860")
# 如果 Fish Speech 需要 API Key（自建一般不需要）
FISH_SPEECH_API_KEY = os.getenv("FISH_SPEECH_API_KEY", "")

# ==================== ASR 配置 (FunASR SenseVoice) ====================
# FunASR 在本地运行，不需要外部 API Key
# 可通过环境变量控制模型和设备
ASR_MODEL = os.getenv("ASR_MODEL", "iic/SenseVoiceSmall")
ASR_DEVICE = os.getenv("ASR_DEVICE", "cpu")  # 可选: cpu, cuda:0, mps

# ==================== 旧版兼容（不再使用） ====================
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY", "")
ELEVENLABS_BASE_URL = "https://api.elevenlabs.io/v1"
WHISPER_API_KEY = os.getenv("WHISPER_API_KEY", "")
WHISPER_API_URL = os.getenv("WHISPER_API_URL", "https://api.openai.com/v1/audio/transcriptions")

# ==================== 配额限制 ====================
# Fish Speech 本地部署无额度限制，保留用于 UI 显示
QUOTA_LIMIT = int(os.getenv("QUOTA_LIMIT", "99999999"))

# ==================== 上传限制 ====================
MAX_UPLOAD_SIZE = 50 * 1024 * 1024  # 50MB
ALLOWED_AUDIO_TYPES = {"audio/mpeg", "audio/wav", "audio/x-wav", "audio/mp4", "audio/webm"}

# ==================== 临时文件清理时间（秒） ====================
TEMP_FILE_TTL = 7 * 24 * 3600  # 7 天
