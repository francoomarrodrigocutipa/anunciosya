import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import AdvertiserDependency, CsrfDependency
from app.auth.models import Advertiser
from app.auth.profile_schemas import (
    AdvertiserProfileNameUpdate,
    AdvertiserProfileResponse,
    AdvertiserProfileUpdate,
    ContactCreate,
    ContactCreateResponse,
    ContactListResponse,
    SavedContactResponse,
)
from app.auth.profile_service import (
    AdvertiserProfileService,
    ContactNotFoundError,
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
    auth: AdvertiserDependency,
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
    auth: AdvertiserDependency,
    _csrf: CsrfDependency,
    session: DatabaseSession,
) -> AdvertiserProfileResponse | JSONResponse:
    return await save_profile(payload, auth, session)


@router.patch("", response_model=AdvertiserProfileResponse)
async def update_profile_name(
    payload: AdvertiserProfileNameUpdate,
    auth: AdvertiserDependency,
    _csrf: CsrfDependency,
    session: DatabaseSession,
) -> AdvertiserProfileResponse | JSONResponse:
    return await save_profile(payload, auth, session)


async def save_profile(
    payload: AdvertiserProfileNameUpdate,
    auth: AdvertiserDependency,
    session: AsyncSession,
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


async def contact_list(advertiser: Advertiser, session: AsyncSession) -> ContactListResponse:
    contacts = await AdvertiserRepository(session).list_contacts(advertiser.id)
    return ContactListResponse(
        items=[SavedContactResponse.model_validate(contact) for contact in contacts],
        profile_name=advertiser.profile_name,
        updated_at=advertiser.updated_at,
    )


@router.get("/contacts")
async def get_contacts(auth: AdvertiserDependency, session: DatabaseSession) -> ContactListResponse:
    return await contact_list(auth.advertiser, session)


@router.post("/contacts")
async def save_contact(
    payload: ContactCreate,
    auth: AdvertiserDependency,
    _csrf: CsrfDependency,
    session: DatabaseSession,
) -> ContactCreateResponse:
    try:
        advertiser, contact = await service_for(session).add_contact(
            auth.advertiser.id, phone=payload.phone, email=payload.email
        )
        response = await contact_list(advertiser, session)
        await session.commit()
    except ProfileNotFoundError as exc:
        raise HTTPException(status_code=401, detail="Autenticación requerida.") from exc
    return ContactCreateResponse(**response.model_dump(), contact_id=contact.id)


@router.delete("/contacts/{contact_id}")
async def delete_contact(
    contact_id: uuid.UUID,
    auth: AdvertiserDependency,
    _csrf: CsrfDependency,
    session: DatabaseSession,
) -> ContactListResponse:
    try:
        advertiser = await service_for(session).delete_contact(auth.advertiser.id, contact_id)
        response = await contact_list(advertiser, session)
        await session.commit()
    except (ContactNotFoundError, ProfileNotFoundError) as exc:
        raise HTTPException(status_code=404, detail="Contacto no disponible.") from exc
    return response
