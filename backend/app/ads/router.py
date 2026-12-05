import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.ads.repository import AdRepository
from app.ads.schemas import (
    ActivationResponse,
    AdCreateRequest,
    AdUpdateRequest,
    ExpirationSummaryResponse,
    PaymentSimulationResponse,
    PrivateAdListResponse,
    PrivateAdResponse,
)
from app.ads.service import (
    AdEditConflictError,
    AdNotActivatableError,
    AdNotDeletableError,
    AdNotEditableError,
    AdNotWithdrawableError,
    AdValidationError,
    AdvertiserAdService,
    AlreadyPublishedError,
    PaymentAlreadyDecidedError,
    PaymentConflictError,
    PaymentNotFoundError,
    PrivateAdNotFoundError,
)
from app.auth.dependencies import AdvertiserDependency, AppSettings, CsrfDependency
from app.core.errors import error_body
from app.database.session import get_session
from app.locations.repository import LocationRepository

router = APIRouter(prefix="/advertiser/ads", tags=["advertiser-ads"])
DatabaseSession = Annotated[AsyncSession, Depends(get_session)]


def require_test_payment_simulation(settings: AppSettings) -> None:
    if not settings.payment_simulation_enabled:
        raise HTTPException(status_code=404, detail="Simulación no disponible.")


def service_for(session: AsyncSession) -> AdvertiserAdService:
    return AdvertiserAdService(
        ads=AdRepository(session),
        locations=LocationRepository(session),
    )


async def payment_error_response(
    session: AsyncSession,
    exc: Exception,
) -> JSONResponse:
    await session.rollback()
    if isinstance(exc, PrivateAdNotFoundError):
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=error_body("ad_not_available", "Anuncio no disponible."),
        )
    if isinstance(exc, PaymentNotFoundError):
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=error_body(
                "payment_not_available",
                "Simulación no disponible.",
            ),
        )
    if isinstance(exc, AlreadyPublishedError):
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=error_body(
                "already_published",
                "El anuncio ya está publicado.",
            ),
        )
    if isinstance(exc, AdNotActivatableError):
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=error_body(
                "ad_not_activatable",
                "El anuncio ya no se puede activar.",
            ),
        )
    if isinstance(exc, PaymentConflictError):
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=error_body(
                "payment_conflict",
                "El anuncio cambió. Revisa su versión actual antes de publicarlo.",
            ),
        )
    if isinstance(exc, PaymentAlreadyDecidedError):
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=error_body(
                "payment_already_decided",
                "La simulación ya fue confirmada o cancelada.",
            ),
        )
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content=error_body(
            "payment_conflict",
            "No fue posible completar la simulación en su estado actual.",
        ),
    )


@router.post(
    "",
    response_model=PrivateAdResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_ad(
    payload: AdCreateRequest,
    auth: AdvertiserDependency,
    _csrf: CsrfDependency,
    session: DatabaseSession,
) -> PrivateAdResponse | JSONResponse:
    try:
        record = await service_for(session).create(auth.advertiser.id, payload)
        await session.commit()
    except AdValidationError as exc:
        await session.rollback()
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content=error_body(
                "validation_error",
                "El anuncio contiene datos inválidos.",
                exc.fields,
            ),
        )
    return PrivateAdResponse.from_record(record)


@router.put("/{ad_id}", response_model=PrivateAdResponse)
async def update_ad(
    ad_id: uuid.UUID,
    payload: AdUpdateRequest,
    auth: AdvertiserDependency,
    _csrf: CsrfDependency,
    session: DatabaseSession,
) -> PrivateAdResponse | JSONResponse:
    try:
        record = await service_for(session).update(
            ad_id,
            auth.advertiser.id,
            payload,
        )
        await session.commit()
    except AdValidationError as exc:
        await session.rollback()
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content=error_body(
                "validation_error",
                "El anuncio contiene datos inválidos.",
                exc.fields,
            ),
        )
    except PrivateAdNotFoundError:
        await session.rollback()
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=error_body("ad_not_available", "Anuncio no disponible."),
        )
    except AdNotEditableError:
        await session.rollback()
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=error_body(
                "ad_not_editable",
                "El anuncio ya no está disponible para edición.",
            ),
        )
    except AdEditConflictError:
        await session.rollback()
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=error_body(
                "edit_conflict",
                "El anuncio cambió. Recarga la información antes de guardar.",
            ),
        )
    return PrivateAdResponse.from_record(record)


@router.delete(
    "/{ad_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
)
async def delete_ad(
    ad_id: uuid.UUID,
    auth: AdvertiserDependency,
    _csrf: CsrfDependency,
    session: DatabaseSession,
) -> Response:
    try:
        await service_for(session).delete(ad_id, auth.advertiser.id)
        await session.commit()
    except PrivateAdNotFoundError:
        await session.rollback()
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=error_body("ad_not_available", "Anuncio no disponible."),
        )
    except AdNotDeletableError:
        await session.rollback()
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=error_body(
                "ad_not_deletable",
                "El anuncio ya no está disponible para eliminación.",
            ),
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/{ad_id}/withdraw",
    response_model=PrivateAdResponse,
    responses={
        401: {"description": "Autenticación requerida"},
        403: {"description": "Validación CSRF requerida"},
        404: {"description": "Anuncio no disponible"},
        409: {"description": "El anuncio no se puede retirar en su estado actual"},
    },
)
async def withdraw_ad(
    ad_id: uuid.UUID,
    auth: AdvertiserDependency,
    _csrf: CsrfDependency,
    session: DatabaseSession,
) -> PrivateAdResponse | JSONResponse:
    try:
        record = await service_for(session).withdraw(ad_id, auth.advertiser.id)
        await session.commit()
    except PrivateAdNotFoundError:
        await session.rollback()
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=error_body("ad_not_available", "Anuncio no disponible."),
        )
    except AdNotWithdrawableError:
        await session.rollback()
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=error_body(
                "ad_not_withdrawable",
                "El anuncio ya no está disponible para retiro.",
            ),
        )
    return PrivateAdResponse.from_record(record)


@router.get("", response_model=PrivateAdListResponse)
async def list_ads(
    auth: AdvertiserDependency,
    session: DatabaseSession,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=20)] = 20,
) -> PrivateAdListResponse:
    result = await service_for(session).list_for_owner(
        auth.advertiser.id,
        page,
        page_size,
    )
    return PrivateAdListResponse(
        items=[PrivateAdResponse.from_record(item) for item in result.items],
        page=result.page,
        page_size=result.page_size,
        total_items=result.total_items,
        total_pages=result.total_pages,
    )


@router.get(
    "/expiration-summary",
    response_model=ExpirationSummaryResponse,
    responses={401: {"description": "Sesión ausente, expirada o revocada."}},
)
async def get_expiration_summary(
    auth: AdvertiserDependency,
    session: DatabaseSession,
) -> ExpirationSummaryResponse:
    result = await service_for(session).expiration_summary(auth.advertiser.id)
    return ExpirationSummaryResponse(
        active=result.active,
        expiring_soon=result.expiring_soon,
        expired=result.expired,
    )


@router.get("/{ad_id}", response_model=PrivateAdResponse)
async def get_ad(
    ad_id: uuid.UUID,
    auth: AdvertiserDependency,
    session: DatabaseSession,
) -> PrivateAdResponse:
    try:
        record = await service_for(session).get_for_owner(
            ad_id,
            auth.advertiser.id,
        )
    except PrivateAdNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Anuncio no disponible.",
        ) from exc
    return PrivateAdResponse.from_record(record)


@router.post(
    "/{ad_id}/payment-simulations",
    dependencies=[Depends(require_test_payment_simulation)],
    response_model=PaymentSimulationResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        200: {"model": PaymentSimulationResponse},
        401: {"description": "Autenticación requerida"},
        403: {"description": "Validación CSRF requerida"},
        404: {"description": "Anuncio no disponible"},
        409: {"description": "Anuncio no activable o conflicto"},
        500: {"description": "Error interno; transacción revertida"},
    },
)
async def begin_payment_simulation(
    ad_id: uuid.UUID,
    auth: AdvertiserDependency,
    _csrf: CsrfDependency,
    session: DatabaseSession,
) -> PaymentSimulationResponse | JSONResponse:
    try:
        result = await service_for(session).begin_payment_simulation(
            ad_id,
            auth.advertiser.id,
        )
        await session.commit()
    except (
        PrivateAdNotFoundError,
        AdNotActivatableError,
        AlreadyPublishedError,
        IntegrityError,
    ) as exc:
        return await payment_error_response(session, exc)

    response = PaymentSimulationResponse.from_entities(
        result.payment,
        result.ad.ad,
    )
    if not result.created:
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content=jsonable_encoder(response),
        )
    return response


@router.post(
    "/{ad_id}/payment-simulations/{payment_id}/confirm",
    dependencies=[Depends(require_test_payment_simulation)],
    response_model=ActivationResponse,
    responses={
        401: {"description": "Autenticación requerida"},
        403: {"description": "Validación CSRF requerida"},
        404: {"description": "Anuncio o simulación no disponible"},
        409: {"description": "Conflicto de estado, versión o publicación"},
        500: {"description": "Error interno; transacción revertida"},
    },
)
async def confirm_payment_simulation(
    ad_id: uuid.UUID,
    payment_id: uuid.UUID,
    auth: AdvertiserDependency,
    _csrf: CsrfDependency,
    session: DatabaseSession,
) -> ActivationResponse | JSONResponse:
    try:
        result = await service_for(session).confirm_payment_simulation(
            ad_id,
            payment_id,
            auth.advertiser.id,
        )
        await session.commit()
    except (
        PrivateAdNotFoundError,
        PaymentNotFoundError,
        AdNotActivatableError,
        AlreadyPublishedError,
        PaymentConflictError,
        PaymentAlreadyDecidedError,
        IntegrityError,
    ) as exc:
        return await payment_error_response(session, exc)

    return ActivationResponse(
        payment=PaymentSimulationResponse.from_entities(
            result.payment,
            result.ad.ad,
        ),
        ad=PrivateAdResponse.from_record(result.ad),
    )


@router.post(
    "/{ad_id}/payment-simulations/{payment_id}/cancel",
    dependencies=[Depends(require_test_payment_simulation)],
    response_model=PaymentSimulationResponse,
    responses={
        401: {"description": "Autenticación requerida"},
        403: {"description": "Validación CSRF requerida"},
        404: {"description": "Anuncio o simulación no disponible"},
        409: {"description": "La simulación ya no puede cancelarse"},
        500: {"description": "Error interno; transacción revertida"},
    },
)
async def cancel_payment_simulation(
    ad_id: uuid.UUID,
    payment_id: uuid.UUID,
    auth: AdvertiserDependency,
    _csrf: CsrfDependency,
    session: DatabaseSession,
) -> PaymentSimulationResponse | JSONResponse:
    try:
        result = await service_for(session).cancel_payment_simulation(
            ad_id,
            payment_id,
            auth.advertiser.id,
        )
        await session.commit()
    except (
        PrivateAdNotFoundError,
        PaymentNotFoundError,
        AdNotActivatableError,
        AlreadyPublishedError,
        PaymentAlreadyDecidedError,
    ) as exc:
        return await payment_error_response(session, exc)

    return PaymentSimulationResponse.from_entities(
        result.payment,
        result.ad.ad,
    )
