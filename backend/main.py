from fastapi import FastAPI

from backend.api.routes.chat import router as chat_router
from backend.api.routes.ops import router as ops_router
from backend.core.config import get_settings
from backend.core.logging import configure_logging


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.log_level)
    app = FastAPI(title=settings.app_name, version=settings.build_version)
    app.include_router(ops_router, prefix=settings.api_prefix)
    app.include_router(chat_router, prefix=settings.api_prefix)
    return app


app = create_app()
