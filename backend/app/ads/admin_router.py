import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.ads.models import AdCategory, AdSource, AdStatus
from app.ads.repository import AdRepository
from app.ads.schemas import (
    AdminAdListResponse,
    AdminAdResponse,
    RetireAdRequest,
)
from app.ads.service import (
    AdAlreadyRetiredError,
    AdminAdNotFoundError,
    AdminAdService,
    SearchValidationError,
)
from app.auth.dependencies import AdminDependency, CsrfDependency
from app.core.errors import error_body
from app.database.session import get_session
from app.locations.repository import LocationRepository

router = APIRouter(prefix="/admin/ads", tags=["admin-ads"])
DatabaseSession = Annotated[AsyncSession, Depends(get_session)]


def service_for(session: AsyncSession) -> AdminAdService:
    return AdminAdService(
        ads=AdRepository(session),
        locations=LocationRepository(session),
    )


@router.get(
    "",
    response_model=AdminAdListResponse,
    responses={
        401: {"description": "Autenticación requerida"},
        403: {"description": "Rol administrador requerido"},
        422: {"description": "Filtros inválidos"},
    },
)
async def list_admin_ads(
    _admin: AdminDependency,
    session: DatabaseSession,
    q: Annotated[str | None, Query(max_length=120)] = None,
    ad_status: Annotated[AdStatus | None, Query(alias="status")] = None,
    source: AdSource | None = None,
    category: AdCategory | None = None,
    department_id: uuid.UUID | None = None,
    province_id: uuid.UUID | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=20)] = 20,
) -> AdminAdListResponse | JSONResponse:
    try:
        result = await service_for(session).search(
            query_text=q,
            ad_status=ad_status,
            source=source,
            category=category,
            department_id=department_id,
            province_id=province_id,
            page=page,
            page_size=page_size,
        )
    except SearchValidationError as exc:
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content=error_body(
                "validation_error",
                "Los filtros administrativos no son válidos.",
                exc.fields,
            ),
        )
    return AdminAdListResponse(
        items=[AdminAdResponse.from_record(item) for item in result.items],
        page=result.page,
        page_size=result.page_size,
        total_items=result.total_items,
        total_pages=result.total_pages,
    )


@router.get(
    "/{ad_id}",
    response_model=AdminAdResponse,
    responses={
        401: {"description": "Autenticación requerida"},
        403: {"description": "Rol administrador requerido"},
        404: {"description": "Anuncio no disponible"},
        422: {"description": "Identificador inválido"},
    },
)
async def get_admin_ad(
    ad_id: uuid.UUID,
    _admin: AdminDependency,
    session: DatabaseSession,
) -> AdminAdResponse | JSONResponse:
    try:
        record = await service_for(session).get(ad_id)
    except AdminAdNotFoundError:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=error_body("ad_not_available", "Anuncio no disponible."),
        )
    return AdminAdResponse.from_record(record)


@router.post(
    "/{ad_id}/retire",
    response_model=AdminAdResponse,
    responses={
        401: {"description": "Autenticación requerida"},
        403: {"description": "Rol administrador y CSRF requeridos"},
        404: {"description": "Anuncio no disponible"},
        409: {"description": "El anuncio ya fue retirado"},
        422: {"description": "Motivo inválido"},
        500: {"description": "Error interno; transacción revertida"},
    },
)
async def retire_admin_ad(
    ad_id: uuid.UUID,
    payload: RetireAdRequest,
    admin: AdminDependency,
    _csrf: CsrfDependency,
    session: DatabaseSession,
) -> AdminAdResponse | JSONResponse:
    try:
        record = await service_for(session).retire(
            ad_id,
            admin.advertiser.id,
            payload,
        )
        await session.commit()
    except AdminAdNotFoundError:
        await session.rollback()
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=error_body("ad_not_available", "Anuncio no disponible."),
        )
    except AdAlreadyRetiredError:
        await session.rollback()
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=error_body(
                "ad_already_retired",
                "El anuncio ya fue retirado.",
            ),
        )
    return AdminAdResponse.from_record(record)
