import secrets
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.models import AccountRole
from app.auth.service import AuthContext, AuthService
from app.core.config import Settings, get_settings
from app.database.session import get_session

SESSION_COOKIE = "anunciosya_session"
CSRF_COOKIE = "anunciosya_csrf"
CSRF_HEADER = "X-CSRF-Token"

DatabaseSession = Annotated[AsyncSession, Depends(get_session)]
AppSettings = Annotated[Settings, Depends(get_settings)]


async def require_auth_context(
    request: Request,
    session: DatabaseSession,
    settings: AppSettings,
) -> AuthContext:
    token = request.cookies.get(SESSION_COOKIE)
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Autenticación requerida.",
        )
    context = await AuthService(session, settings).resolve_session(token)
    if context is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Autenticación requerida.",
        )
    return context


def require_csrf(request: Request) -> None:
    cookie_token = request.cookies.get(CSRF_COOKIE)
    header_token = request.headers.get(CSRF_HEADER)
    if (
        not cookie_token
        or not header_token
        or not secrets.compare_digest(cookie_token, header_token)
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Validación de seguridad requerida.",
        )


AuthDependency = Annotated[AuthContext, Depends(require_auth_context)]
CsrfDependency = Annotated[None, Depends(require_csrf)]


async def require_admin_context(auth: AuthDependency) -> AuthContext:
    if auth.advertiser.role != AccountRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acceso administrativo requerido.",
        )
    return auth


AdminDependency = Annotated[AuthContext, Depends(require_admin_context)]
