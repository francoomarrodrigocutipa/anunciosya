from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.errors import register_exception_handlers


def create_app() -> FastAPI:
    settings = get_settings()
    application = FastAPI(
        title="AnunciosYa API",
        version="0.1.0",
        debug=settings.debug,
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin).rstrip("/") for origin in settings.cors_origins],
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Accept", "Content-Type", "X-CSRF-Token"],
    )
    register_exception_handlers(application)
    application.include_router(api_router)

    @application.get("/api/v1/health", tags=["system"])
    async def health(details: bool = Query(default=False)) -> dict[str, str]:
        response = {"status": "ok"}
        if details:
            response["environment"] = settings.environment
        return response

    return application


app = create_app()
