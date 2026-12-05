import secrets
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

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


async def require_advertiser(auth: AuthDependency, settings: AppSettings) -> AuthContext:
    if auth.advertiser.id in settings.payment_reviewer_ids:
        raise HTTPException(
            status_code=403, detail="Esta cuenta está dedicada a la revisión de pagos."
        )
    return auth


async def require_payment_reviewer(auth: AuthDependency, settings: AppSettings) -> AuthContext:
    if auth.advertiser.id not in settings.payment_reviewer_ids:
        raise HTTPException(status_code=403, detail="No tienes permiso para revisar pagos.")
    return auth


AdvertiserDependency = Annotated[AuthContext, Depends(require_advertiser)]
PaymentReviewer = Annotated[AuthContext, Depends(require_payment_reviewer)]
