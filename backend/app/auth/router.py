from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import (
    CSRF_COOKIE,
    SESSION_COOKIE,
    AuthDependency,
    CsrfDependency,
)
from app.auth.models import Advertiser
from app.auth.schemas import AdvertiserResponse, LoginRequest, RegisterRequest
from app.auth.service import (
    AuthService,
    EmailAlreadyRegisteredError,
    InvalidCredentialsError,
)
from app.core.config import Settings, get_settings
from app.database.session import get_session

router = APIRouter(prefix="/auth", tags=["auth"])
DatabaseSession = Annotated[AsyncSession, Depends(get_session)]
AppSettings = Annotated[Settings, Depends(get_settings)]


def session_advertiser(advertiser: Advertiser, settings: Settings) -> AdvertiserResponse:
    return AdvertiserResponse(
        id=advertiser.id,
        email=advertiser.email,
        can_review_payments=advertiser.id in settings.payment_reviewer_ids,
    )


def set_auth_cookies(
    response: Response,
    token: str,
    csrf_token: str,
    settings: Settings,
) -> None:
    max_age = settings.session_ttl_hours * 60 * 60
    response.set_cookie(
        SESSION_COOKIE,
        token,
        max_age=max_age,
        httponly=True,
        secure=settings.session_cookie_secure,
        samesite="lax",
        path="/",
    )
    response.set_cookie(
        CSRF_COOKIE,
        csrf_token,
        max_age=max_age,
        httponly=False,
        secure=settings.session_cookie_secure,
        samesite="lax",
        path="/",
    )


def clear_auth_cookies(response: Response, settings: Settings) -> None:
    response.delete_cookie(
        SESSION_COOKIE,
        httponly=True,
        secure=settings.session_cookie_secure,
        samesite="lax",
        path="/",
    )
    response.delete_cookie(
        CSRF_COOKIE,
        httponly=False,
        secure=settings.session_cookie_secure,
        samesite="lax",
        path="/",
    )


@router.post(
    "/register",
    response_model=AdvertiserResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register(
    payload: RegisterRequest,
    session: DatabaseSession,
    settings: AppSettings,
) -> AdvertiserResponse:
    try:
        advertiser = await AuthService(session, settings).register(
            str(payload.email),
            payload.password.get_secret_value(),
        )
        await session.commit()
    except (EmailAlreadyRegisteredError, IntegrityError) as exc:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe una cuenta con ese correo.",
        ) from exc
    return AdvertiserResponse.model_validate(advertiser)


@router.post("/login", response_model=AdvertiserResponse)
async def login(
    payload: LoginRequest,
    response: Response,
    session: DatabaseSession,
    settings: AppSettings,
) -> AdvertiserResponse:
    try:
        new_session = await AuthService(session, settings).login(
            str(payload.email),
            payload.password.get_secret_value(),
        )
        await session.commit()
    except InvalidCredentialsError as exc:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Correo o contraseña incorrectos.",
        ) from exc

    set_auth_cookies(
        response,
        new_session.token,
        new_session.csrf_token,
        settings,
    )
    return session_advertiser(new_session.advertiser, settings)


@router.get("/me", response_model=AdvertiserResponse)
async def me(auth: AuthDependency, settings: AppSettings) -> AdvertiserResponse:
    return session_advertiser(auth.advertiser, settings)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    response: Response,
    auth: AuthDependency,
    _csrf: CsrfDependency,
    session: DatabaseSession,
    settings: AppSettings,
) -> None:
    await AuthService(session, settings).logout(auth.session)
    await session.commit()
    clear_auth_cookies(response, settings)
