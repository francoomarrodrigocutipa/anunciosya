import math
import uuid
from datetime import timedelta, timezone
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, Response
from pydantic import Field
from sqlalchemy import Select, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.ads.models import Ad, AdStatus, PaymentReceipt, ReceiptStatus
from app.ads.payment_schemas import (
    ApprovePayment,
    PaymentReview,
    PaymentReviewPage,
    ReceiptSummary,
    RejectPayment,
    reference_key,
)
from app.ads.repository import AdRepository
from app.ads.service import publish_ad
from app.auth.dependencies import CsrfDependency, DatabaseSession, PaymentReviewer
from app.auth.models import Advertiser

router = APIRouter(prefix="/payment-reviews", tags=["payment-reviews"])
Decision = Annotated[ApprovePayment | RejectPayment, Field(discriminator="status")]
PAGE_SIZE = 20
PERU_TIME = timezone(timedelta(hours=-5))


def review_query() -> Select[tuple[PaymentReceipt, str, str]]:
    return (
        select(PaymentReceipt, Ad.title, Advertiser.email)
        .join(Ad, Ad.id == PaymentReceipt.ad_id)
        .join(Advertiser, Advertiser.id == PaymentReceipt.advertiser_id)
    )


async def review_record(
    session: AsyncSession, receipt_id: uuid.UUID
) -> tuple[PaymentReceipt, str, str]:
    result = await session.execute(review_query().where(PaymentReceipt.id == receipt_id))
    row = result.one_or_none()
    if row is None:
        raise HTTPException(status_code=404, detail="Comprobante no disponible.")
    return (row[0], row[1], row[2])


def review_response(receipt: PaymentReceipt, title: str, email: str) -> PaymentReview:
    return PaymentReview(
        **ReceiptSummary.model_validate(receipt).model_dump(),
        ad_id=receipt.ad_id,
        ad_title=title,
        advertiser_email=email,
        reviewer_id=receipt.reviewer_id,
        verified_payment_date=receipt.verified_payment_date,
        verified_reference=receipt.verified_reference,
    )


@router.get("")
async def list_reviews(
    _reviewer: PaymentReviewer,
    session: DatabaseSession,
    status: ReceiptStatus = ReceiptStatus.PENDING,
    page: Annotated[int, Query(ge=1, le=10000)] = 1,
) -> PaymentReviewPage:
    query = review_query().where(PaymentReceipt.status == status)
    if status == ReceiptStatus.PENDING:
        query = query.where(Ad.status == AdStatus.DRAFT)
        order = (PaymentReceipt.created_at, PaymentReceipt.id)
    else:
        order = (PaymentReceipt.decided_at.desc(), PaymentReceipt.id.desc())
    total = await session.scalar(select(func.count()).select_from(query.subquery())) or 0
    rows = await session.execute(
        query.order_by(*order).offset((page - 1) * PAGE_SIZE).limit(PAGE_SIZE)
    )
    return PaymentReviewPage(
        items=[review_response(*row) for row in rows],
        page=page,
        total_pages=math.ceil(total / PAGE_SIZE),
        total_items=total,
    )


@router.get("/{receipt_id}")
async def get_review(
    receipt_id: uuid.UUID,
    _reviewer: PaymentReviewer,
    session: DatabaseSession,
) -> PaymentReview:
    return review_response(*(await review_record(session, receipt_id)))


@router.get("/{receipt_id}/receipt", response_class=Response)
async def get_review_image(
    receipt_id: uuid.UUID,
    _reviewer: PaymentReviewer,
    session: DatabaseSession,
) -> Response:
    image = await session.scalar(
        select(PaymentReceipt.image).where(PaymentReceipt.id == receipt_id)
    )
    if image is None:
        raise HTTPException(status_code=404, detail="Comprobante no disponible.")
    return Response(
        content=image, media_type="image/jpeg", headers={"Cache-Control": "private, no-store"}
    )


@router.post("/{receipt_id}/decision")
async def decide_review(
    receipt_id: uuid.UUID,
    payload: Decision,
    reviewer: PaymentReviewer,
    _csrf: CsrfDependency,
    session: DatabaseSession,
) -> PaymentReview:
    initial_receipt, _, email = await review_record(session, receipt_id)
    reviewer_id = reviewer.advertiser.id
    if initial_receipt.advertiser_id == reviewer_id:
        raise HTTPException(status_code=403, detail="Otra cuenta revisora debe verificar tu pago.")

    # The uploader, editor and reviewer all acquire the ad lock first.
    repository = AdRepository(session)
    ad = await repository.get_for_owner_for_update(
        initial_receipt.ad_id, initial_receipt.advertiser_id
    )
    receipt = await session.scalar(
        select(PaymentReceipt)
        .where(PaymentReceipt.id == receipt_id)
        .with_for_update(of=PaymentReceipt)
        .execution_options(populate_existing=True)
    )
    if ad is None or receipt is None:
        raise HTTPException(status_code=404, detail="Comprobante no disponible.")
    if receipt.status != ReceiptStatus.PENDING:
        raise HTTPException(status_code=409, detail="Este comprobante ya fue revisado.")
    if ad.status != AdStatus.DRAFT:
        raise HTTPException(status_code=409, detail="El anuncio ya no es un borrador.")

    now = await repository.current_time()
    if isinstance(payload, ApprovePayment):
        if ad.updated_at != receipt.ad_updated_at:
            raise HTTPException(
                status_code=409, detail="El anuncio cambió desde el envío del comprobante."
            )
        verified_reference = reference_key(payload.verified_reference)
        if verified_reference != reference_key(receipt.operation_reference):
            raise HTTPException(
                status_code=422,
                detail="La operación del abono debe coincidir con el número enviado.",
            )
        if payload.verified_payment_date > now.astimezone(PERU_TIME).date():
            raise HTTPException(status_code=422, detail="La fecha del abono no puede ser futura.")
        receipt.status = ReceiptStatus.APPROVED
        receipt.verified_reference = verified_reference
        receipt.verified_payment_date = payload.verified_payment_date
        publish_ad(ad, now)
    else:
        receipt.status = ReceiptStatus.REJECTED
        receipt.rejection_reason = payload.reason
        ad.updated_at = now

    receipt.reviewer_id = reviewer_id
    receipt.decided_at = now
    try:
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        constraint = getattr(exc.orig.__cause__, "constraint_name", None)
        if constraint == "uq_payment_receipts_approved_operation":
            raise HTTPException(
                status_code=409, detail="Ese abono ya fue usado para publicar otro anuncio."
            ) from exc
        raise
    return review_response(receipt, ad.title, email)
