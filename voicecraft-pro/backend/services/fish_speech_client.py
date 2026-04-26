# Fish Speech TTS 客户端
# 通过 HTTP API 调用本地部署的 Fish Speech 推理服务
import httpx
import logging
from io import BytesIO
from typing import Optional, List, Dict, Any
from pydub import AudioSegment
from config import FISH_SPEECH_URL, FISH_SPEECH_API_KEY

logger = logging.getLogger(__name__)


def get_headers() -> dict:
    headers = {"Content-Type": "application/json"}
    if FISH_SPEECH_API_KEY:
        headers["Authorization"] = f"Bearer {FISH_SPEECH_API_KEY}"
    return headers


async def generate_tts(
    text: str,
    voice_id: Optional[str] = None,
    reference_audio_path: Optional[str] = None,
    reference_text: Optional[str] = None,
    format: str = "mp3",
    normalize: bool = True,
) -> bytes:
    """
    调用 Fish Speech API 生成语音
    
    Args:
        text: 要合成的文本
        voice_id: 预置音色 ID（或 reference_id）
        reference_audio_path: 参考音频路径（用于声音克隆）
        reference_text: 参考音频对应的文本
        format: 输出格式 mp3/wav
        normalize: 是否标准化音频
        
    Returns:
        音频二进制数据
    """
    url = f"{FISH_SPEECH_URL}/v1/tts"
    
    payload = {
        "text": text,
        "format": format,
        "normalize": normalize,
    }
    
    # 优先使用 voice_id（预置音色）
    if voice_id:
        payload["reference_id"] = voice_id
    # 其次使用参考音频（声音克隆）
    elif reference_audio_path:
        payload["reference_audio"] = reference_audio_path
        if reference_text:
            payload["reference_text"] = reference_text
    
    async with httpx.AsyncClient(timeout=120.0) as client:
        resp = await client.post(url, headers=get_headers(), json=payload)
        
        if resp.status_code != 200:
            err_text = resp.text
            logger.error(f"Fish Speech TTS error: {resp.status_code} {err_text}")
            raise RuntimeError(f"Fish Speech TTS 错误: {resp.status_code} {err_text}")
        
        return resp.content


async def list_voices() -> List[Dict[str, Any]]:
    """
    获取 Fish Speech 可用的预置音色列表
    Fish Speech 本身没有内置音色商店，我们返回一组默认配置
    实际使用时，用户需要先上传参考音频克隆音色
    
    返回格式兼容前端 VoiceInfo 类型
    """
    # Fish Speech 没有内置声音列表 API，我们返回引导信息
    # 实际音色通过用户上传参考音频创建
    return [
        {
            "voice_id": "default",
            "name": "默认音色（需上传参考音频克隆）",
            "provider": "fishspeech",
            "language": "zh",
            "gender": "neutral",
            "accent": "标准",
            "category": "cloned",
            "preview_url": None,
            "labels": {"description": "使用参考音频克隆的自定义音色"},
        }
    ]


def estimate_audio_duration(audio_bytes: bytes) -> float:
    """根据音频文件估算时长（秒）"""
    try:
        audio = AudioSegment.from_file(BytesIO(audio_bytes))
        return len(audio) / 1000.0
    except Exception:
        return 0.0
