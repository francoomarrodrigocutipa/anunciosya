from typing import Annotated

from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import AuthDependency, CsrfDependency
from app.auth.profile_schemas import (
    AdvertiserProfileResponse,
    AdvertiserProfileUpdate,
)
from app.auth.profile_service import (
    AdvertiserProfileService,
    ProfileConflictError,
    ProfileNotFoundError,
)
from app.auth.repository import AdvertiserRepository
from app.core.errors import error_body
from app.database.session import get_session

router = APIRouter(prefix="/advertiser/profile", tags=["advertiser-profile"])
DatabaseSession = Annotated[AsyncSession, Depends(get_session)]


def service_for(session: AsyncSession) -> AdvertiserProfileService:
    return AdvertiserProfileService(AdvertiserRepository(session))


@router.get("", response_model=AdvertiserProfileResponse)
async def get_profile(
    auth: AuthDependency,
    session: DatabaseSession,
) -> AdvertiserProfileResponse | JSONResponse:
    try:
        advertiser = await service_for(session).get(auth.advertiser.id)
    except ProfileNotFoundError:
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content=error_body("http_error", "Autenticación requerida."),
        )
    return AdvertiserProfileResponse.from_advertiser(advertiser)


@router.put("", response_model=AdvertiserProfileResponse)
async def update_profile(
    payload: AdvertiserProfileUpdate,
    auth: AuthDependency,
    _csrf: CsrfDependency,
    session: DatabaseSession,
) -> AdvertiserProfileResponse | JSONResponse:
    try:
        advertiser = await service_for(session).update(
            auth.advertiser.id,
            payload,
        )
        await session.commit()
    except ProfileNotFoundError:
        await session.rollback()
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content=error_body("http_error", "Autenticación requerida."),
        )
    except ProfileConflictError:
        await session.rollback()
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=error_body(
                "profile_conflict",
                "El perfil cambió. Recarga la información antes de guardar.",
            ),
        )
    return AdvertiserProfileResponse.from_advertiser(advertiser)
