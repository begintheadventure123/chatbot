from fastapi import APIRouter, Depends, Request

from backend.api.dependencies import get_runtime
from backend.api.middleware.rate_limit import InMemoryRateLimiter
from backend.core.config import get_settings
from backend.core.contracts import ChatRequest, ChatResponse

router = APIRouter(tags=["chat"])
limiter = InMemoryRateLimiter()


@router.post("/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest, request: Request, runtime=Depends(get_runtime)):
    settings = get_settings()
    await limiter.check(request, settings.public_rate_limit_per_minute, settings.public_rate_limit_per_hour)
    return runtime.handle(payload)


@router.post("/chat/stream")
async def chat_stream(payload: ChatRequest):
    # Streaming is intentionally scaffolded. Keep endpoint shape stable for future SSE/WebSocket implementation.
    return {"status": "not_implemented", "message": "Streaming endpoint is reserved for future async response support."}
