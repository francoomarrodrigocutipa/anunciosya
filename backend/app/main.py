from fastapi import FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from app.api.v1.router import api_router
from app.core.config import Settings, get_settings
from app.core.errors import register_exception_handlers


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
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

    if settings.static_dir is not None:
        static_root = settings.static_dir.resolve()
        index_file = static_root / "index.html"
        if not index_file.is_file():
            raise RuntimeError(
                f"No se encontró el frontend compilado en {static_root}."
            )

        @application.get("/{full_path:path}", include_in_schema=False)
        async def serve_frontend(full_path: str) -> FileResponse:
            if full_path == "api" or full_path.startswith("api/"):
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

            requested = (static_root / full_path).resolve()
            try:
                requested.relative_to(static_root)
            except ValueError as exc:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND
                ) from exc
            if requested.is_file():
                return FileResponse(requested)
            return FileResponse(index_file)

    return application


app = create_app()
