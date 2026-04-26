from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse, Response
import httpx
from config import FISH_SPEECH_URL
from services.fish_speech_client import list_voices

router = APIRouter()


async def proxy_fish_request(method: str, path: str, body: dict = None, query=None):
    """透传请求到 Fish Speech 服务"""
    if not FISH_SPEECH_URL:
        raise HTTPException(status_code=500, detail="Fish Speech 服务未配置")

    url = f"{FISH_SPEECH_URL}/{path}"
    async with httpx.AsyncClient() as client:
        kwargs = {}
        if body:
            kwargs["json"] = body
        if query:
            kwargs["params"] = query

        resp = await client.request(method, url, **kwargs)
        return Response(
            content=resp.content,
            status_code=resp.status_code,
            headers={"content-type": resp.headers.get("content-type", "application/json")},
        )


@router.get("/voices")
async def list_voices_endpoint():
    """返回 Fish Speech 可用的音色列表"""
    voices = await list_voices()
    return {"voices": voices}


@router.get("/voices/{voice_id}")
async def voice_details(voice_id: str):
    """获取音色详情"""
    voices = await list_voices()
    voice = next((v for v in voices if v["voice_id"] == voice_id), None)
    if not voice:
        raise HTTPException(status_code=404, detail="Voice not found")
    return voice


@router.get("/health")
async def fish_speech_health():
    """检查 Fish Speech 服务健康状态"""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(f"{FISH_SPEECH_URL}/")
            return {"status": "ok" if resp.status_code == 200 else "error", "code": resp.status_code}
    except Exception as e:
        return {"status": "error", "message": str(e)}


# 透传所有其他请求到 Fish Speech
@router.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def catch_all(request: Request, path: str):
    body = await request.json() if request.method in ["POST", "PUT", "PATCH"] else None
    return await proxy_fish_request(request.method, path, body)
