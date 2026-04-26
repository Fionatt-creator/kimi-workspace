# ASR 服务 - 使用 FunASR (SenseVoice) 本地推理
import asyncio
import logging
from pathlib import Path
from typing import Optional

from config import ASR_MODEL, ASR_DEVICE

logger = logging.getLogger(__name__)

# 全局模型实例（懒加载）
_asr_model = None

def _load_model():
    """懒加载 FunASR 模型"""
    global _asr_model
    if _asr_model is not None:
        return _asr_model

    logger.info(f"正在加载 ASR 模型: {ASR_MODEL} (设备: {ASR_DEVICE})...")
    try:
        from funasr import AutoModel
        _asr_model = AutoModel(
            model=ASR_MODEL,
            vad_model="fsmn-vad",
            vad_kwargs={"max_single_segment_time": 30000},
            device=ASR_DEVICE,
            disable_pbar=True,
        )
        logger.info("ASR 模型加载完成")
    except Exception as e:
        logger.error(f"ASR 模型加载失败: {e}")
        raise
    return _asr_model


async def transcribe_audio(file_path: str, language: str = "zh") -> dict:
    """
    使用 FunASR SenseVoice 进行语音识别
    
    Args:
        file_path: 音频文件路径
        language: 语言代码 (auto, zh, en, ja, ko, yue)
        
    Returns:
        {
            "segments": [
                {
                    "id": 0,
                    "start": 0.0,
                    "end": 5.2,
                    "text": "转录文本",
                    "words": [
                        {"word": "转录", "start": 0.0, "end": 1.0},
                        ...
                    ]
                }
            ],
            "duration": 120.5
        }
    """
    model = _load_model()

    # 在线程池中运行模型推理，避免阻塞事件循环
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(
        None,
        lambda: model.generate(
            input=file_path,
            language=language,
            use_itn=True,
        )
    )

    # FunASR 返回格式处理
    if not result or len(result) == 0:
        return {"segments": [], "duration": 0.0}

    raw = result[0]
    text = raw.get("text", "")
    timestamp = raw.get("timestamp", [])

    # 构建 segments（SenseVoiceSmall 不输出逐字时间戳，我们按整句处理）
    segments = []
    if text:
        # 估算音频时长
        from pydub import AudioSegment
        try:
            audio = AudioSegment.from_file(file_path)
            duration = len(audio) / 1000.0
        except Exception:
            duration = 0.0

        # 按标点分句
        import re
        sentences = re.split(r'([。！？；\.\!\?\;])', text)
        # 合并标点和前面的句子
        merged = []
        i = 0
        while i < len(sentences):
            if i + 1 < len(sentences) and sentences[i + 1] in '。！？；.!?;':
                merged.append(sentences[i] + sentences[i + 1])
                i += 2
            else:
                if sentences[i].strip():
                    merged.append(sentences[i])
                i += 1

        # 如果有时间戳信息，按时间戳分句
        if timestamp and len(timestamp) > 0:
            # timestamp 格式: [[start, end], [start, end], ...] 对应每个词
            words = []
            for (start_ms, end_ms), word in zip(timestamp, text.split()):
                words.append({
                    "word": word,
                    "start": start_ms / 1000.0,
                    "end": end_ms / 1000.0,
                })

            # 简单分句：按标点分
            seg_texts = merged if merged else [text]
            seg_duration = duration / len(seg_texts) if seg_texts else duration
            for idx, seg_text in enumerate(seg_texts):
                start = idx * seg_duration
                end = (idx + 1) * seg_duration
                # 估算字数分词
                seg_words = []
                word_len = len(seg_text)
                for w_idx, char in enumerate(seg_text):
                    word_start = start + w_idx * (end - start) / max(word_len, 1)
                    word_end = start + (w_idx + 1) * (end - start) / max(word_len, 1)
                    seg_words.append({"word": char, "start": word_start, "end": word_end})

                segments.append({
                    "id": idx,
                    "start": round(start, 2),
                    "end": round(end, 2),
                    "text": seg_text.strip(),
                    "words": seg_words,
                })
        else:
            # 没有时间戳，整句处理
            seg_texts = merged if merged else [text]
            seg_duration = duration / len(seg_texts) if seg_texts else duration
            for idx, seg_text in enumerate(seg_texts):
                segments.append({
                    "id": idx,
                    "start": round(idx * seg_duration, 2),
                    "end": round((idx + 1) * seg_duration, 2),
                    "text": seg_text.strip(),
                    "words": [],
                })

        return {
            "segments": segments,
            "duration": round(duration, 2),
        }

    return {"segments": [], "duration": 0.0}
