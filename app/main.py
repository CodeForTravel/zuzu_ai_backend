# app/main.py
from fastapi import FastAPI
from app.core.config import settings
from app.core.logging import setup_logging
from app.core.exceptions import AppException, app_exception_handler
from app.api.v1.health import router as health_router
from app.api.v1.routers.chat import router as chat_router
from app.api.v1.routers.context import router as context_router


def create_app() -> FastAPI:
    setup_logging()

    app = FastAPI(
        title=settings.APP_NAME,
        version="0.1.0",
    )

    app.add_exception_handler(AppException, app_exception_handler)

    app.include_router(health_router, prefix="/api/v1", tags=["Health"])
    app.include_router(chat_router, prefix="/api/v1", tags=["Chat"])
    app.include_router(context_router, prefix="/api/v1", tags=["Context"])

    return app


app = create_app()
