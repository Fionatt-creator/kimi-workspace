from fastapi import APIRouter, BackgroundTasks, UploadFile, File
from fastapi.responses import FileResponse
import uuid
from pathlib import Path
from config import AUDIO_DIR, FISH_SPEECH_URL
from models.schemas import TTSGenerateRequest, TTSGenerateResponse
from services.fish_speech_client import generate_tts, estimate_audio_duration
import logging

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/generate", response_model=TTSGenerateResponse)
async def generate_tts_endpoint(request: TTSGenerateRequest, background_tasks: BackgroundTasks):
    """使用 Fish Speech 生成 TTS"""
    if not FISH_SPEECH_URL:
        return TTSGenerateResponse(success=False, error="NO_TTS_SERVICE", message="Fish Speech 服务未配置")

    text_len = len(request.text)

    try:
        # 调用 Fish Speech 生成音频
        audio_bytes = await generate_tts(
            text=request.text,
            voice_id=request.voice_id,
            format="mp3",
        )

        # 保存音频文件
        blob_id = f"tts_{uuid.uuid4().hex[:12]}"
        file_path = AUDIO_DIR / "tts" / f"{blob_id}.mp3"
        file_path.write_bytes(audio_bytes)

        # 估算时长
        duration = estimate_audio_duration(audio_bytes)

        return TTSGenerateResponse(
            success=True,
            audio_url=f"/api/v1/audio/download/{blob_id}",
            duration=duration,
            characters_used=text_len,
            remaining_quota=999999,  # 本地部署无限制
        )

    except Exception as e:
        logger.error(f"TTS generation failed: {e}")
        return TTSGenerateResponse(success=False, error="TTS_ERROR", message=str(e))


# 声音克隆接口：上传参考音频，生成克隆音色
@router.post("/clone")
async def clone_voice(
    text: str,
    reference_audio: UploadFile = File(...),
    reference_text: str = "",
):
    """
    上传参考音频，使用 Fish Speech 声音克隆功能生成语音
    """
    try:
        # 保存参考音频
        ref_blob_id = f"ref_{uuid.uuid4().hex[:12]}"
        ref_path = AUDIO_DIR / "upload" / f"{ref_blob_id}.wav"
        ref_content = await reference_audio.read()
        ref_path.write_bytes(ref_content)

        # 调用 Fish Speech 克隆生成
        audio_bytes = await generate_tts(
            text=text,
            reference_audio_path=str(ref_path),
            reference_text=reference_text or text,
            format="mp3",
        )

        # 保存生成的音频
        blob_id = f"tts_{uuid.uuid4().hex[:12]}"
        file_path = AUDIO_DIR / "tts" / f"{blob_id}.mp3"
        file_path.write_bytes(audio_bytes)

        duration = estimate_audio_duration(audio_bytes)

        return {
            "success": True,
            "audio_url": f"/api/v1/audio/download/{blob_id}",
            "duration": duration,
            "reference_id": ref_blob_id,
        }
    except Exception as e:
        logger.error(f"Voice clone failed: {e}")
        return {"success": False, "error": str(e)}
