import logging
from collections import defaultdict
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger(__name__)


def error_body(
    code: str,
    message: str,
    fields: dict[str, list[str]] | None = None,
) -> dict[str, Any]:
    error: dict[str, Any] = {"code": code, "message": message}
    if fields:
        error["fields"] = fields
    return {"error": error}


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(
        _request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        fields: defaultdict[str, list[str]] = defaultdict(list)
        for issue in exc.errors():
            location = ".".join(str(part) for part in issue["loc"] if part != "body")
            fields[location or "request"].append(issue["msg"])
        return JSONResponse(
            status_code=422,
            content=error_body(
                "validation_error",
                "La solicitud contiene datos inválidos.",
                dict(fields),
            ),
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_error_handler(
        _request: Request,
        exc: StarletteHTTPException,
    ) -> JSONResponse:
        message = exc.detail if isinstance(exc.detail, str) else "La solicitud no pudo completarse."
        return JSONResponse(
            status_code=exc.status_code,
            content=error_body("http_error", message),
        )

    @app.exception_handler(Exception)
    async def unexpected_error_handler(
        _request: Request,
        exc: Exception,
    ) -> JSONResponse:
        logger.exception("Error no controlado en la aplicación", exc_info=exc)
        return JSONResponse(
            status_code=500,
            content=error_body(
                "internal_error",
                "Ocurrió un error interno. Inténtalo nuevamente.",
            ),
        )
