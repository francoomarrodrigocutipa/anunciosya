import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.ads.models import AdCategory
from app.ads.repository import AdRepository
from app.ads.schemas import (
    PublicAdDetailResponse,
    PublicAdListResponse,
    PublicAdSummaryResponse,
)
from app.ads.service import (
    PublicAdNotFoundError,
    PublicAdSearchService,
    SearchValidationError,
)
from app.core.errors import error_body
from app.database.session import get_session
from app.locations.repository import LocationRepository

router = APIRouter(prefix="/ads", tags=["public-ads"])
DatabaseSession = Annotated[AsyncSession, Depends(get_session)]


@router.get("", response_model=PublicAdListResponse)
async def search_ads(
    session: DatabaseSession,
    q: Annotated[
        str | None,
        Query(
            max_length=120,
            pattern=r"^[^\x00]*$",
            description="Palabras en el título o la descripción",
        ),
    ] = None,
    department_id: uuid.UUID | None = None,
    province_id: uuid.UUID | None = None,
    category: AdCategory | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=20)] = 20,
) -> PublicAdListResponse | JSONResponse:
    service = PublicAdSearchService(
        ads=AdRepository(session),
        locations=LocationRepository(session),
    )
    try:
        result = await service.search(
            query_text=q,
            department_id=department_id,
            province_id=province_id,
            category=category,
            page=page,
            page_size=page_size,
        )
    except SearchValidationError as exc:
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content=error_body(
                "validation_error",
                "Los filtros de búsqueda no son válidos.",
                exc.fields,
            ),
        )
    return PublicAdListResponse(
        items=[PublicAdSummaryResponse.from_record(item) for item in result.items],
        page=result.page,
        page_size=result.page_size,
        total_items=result.total_items,
        total_pages=result.total_pages,
    )


@router.get(
    "/{ad_id}",
    response_model=PublicAdDetailResponse,
    response_model_exclude_none=True,
    responses={404: {"description": "Anuncio no disponible."}},
)
async def get_ad_detail(
    ad_id: uuid.UUID,
    session: DatabaseSession,
) -> PublicAdDetailResponse:
    service = PublicAdSearchService(
        ads=AdRepository(session),
        locations=LocationRepository(session),
    )
    try:
        record = await service.get_detail(ad_id)
    except PublicAdNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Anuncio no disponible.",
        ) from exc
    return PublicAdDetailResponse.from_record(record)
