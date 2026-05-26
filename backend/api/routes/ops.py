from datetime import UTC, datetime

from fastapi import APIRouter

from backend.core.config import get_settings

router = APIRouter(tags=["operations"])


@router.get("/health")
async def health():
    return {"status": "ok"}


@router.get("/ready")
async def ready():
    return {"status": "ready"}


@router.get("/version")
async def version():
    settings = get_settings()
    return {"app": settings.app_name, "version": settings.build_version, "environment": settings.environment}


@router.get("/data-status")
async def data_status():
    return {
        "status": "unknown",
        "message": "Wire to sync audit repository for production data freshness checks.",
        "checked_at": datetime.now(UTC).isoformat(),
    }
