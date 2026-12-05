import uuid
from base64 import b64decode
from binascii import Error as Base64Error
from io import BytesIO
from typing import Literal

from fastapi import APIRouter, HTTPException, Request, Response
from PIL import Image, ImageOps
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, ValidationError, field_validator
from starlette.concurrency import run_in_threadpool

from app.ads.models import Ad, AdStatus, PaymentReceipt, ReceiptStatus
from app.ads.payment_schemas import ReceiptSummary, validate_operation_reference
from app.ads.repository import AdRepository
from app.ads.schemas import PaymentAdSummary
from app.auth.dependencies import AdvertiserDependency, AppSettings, CsrfDependency, DatabaseSession

router = APIRouter(
    prefix="/advertiser/ads/{ad_id}/payment-receipt",
    tags=["advertiser-payments"],
)

MAX_REQUEST_BYTES = 3 * 1024 * 1024
MAX_UPLOAD_BYTES = 2 * 1024 * 1024
MAX_STORED_BYTES = 1024 * 1024
MAX_IMAGE_PIXELS = 12_000_000


class ReceiptSubmission(BaseModel):
    model_config = ConfigDict(extra="forbid")

    operation_reference: str
    expected_updated_at: AwareDatetime
    image_base64: str = Field(min_length=1)

    @field_validator("operation_reference")
    @classmethod
    def normalize_reference(cls, value: str) -> str:
        return validate_operation_reference(value)


class ReceiptPaymentResponse(BaseModel):
    ad: PaymentAdSummary
    mode: Literal["receipt", "simulation"]
    amount: Literal[5] = 5
    currency: Literal["PEN"] = "PEN"
    receipt: ReceiptSummary | None


def payment_summary(
    ad: Ad, receipt: PaymentReceipt | None, settings: AppSettings
) -> ReceiptPaymentResponse:
    return ReceiptPaymentResponse(
        ad=PaymentAdSummary.from_ad(ad),
        mode="simulation" if settings.payment_simulation_enabled and receipt is None else "receipt",
        receipt=ReceiptSummary.model_validate(receipt) if receipt is not None else None,
    )


async def read_submission(request: Request) -> ReceiptSubmission:
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > MAX_REQUEST_BYTES:
            raise HTTPException(
                status_code=413, detail="El comprobante excede el tamaño permitido."
            )
        body.extend(chunk)
    try:
        return ReceiptSubmission.model_validate_json(body)
    except ValidationError as exc:
        raise HTTPException(
            status_code=422, detail="Indica el número de operación y adjunta un comprobante válido."
        ) from exc


def receipt_jpeg(encoded: str) -> bytes:
    try:
        uploaded = b64decode(encoded, validate=True)
    except (Base64Error, ValueError) as exc:
        raise HTTPException(
            status_code=422, detail="El comprobante no es una imagen válida."
        ) from exc
    if len(uploaded) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="La imagen debe pesar como máximo 2 MB.")

    try:
        with Image.open(BytesIO(uploaded), formats=("JPEG", "PNG")) as image:
            if (
                image.width * image.height > MAX_IMAGE_PIXELS
                or getattr(image, "is_animated", False)
            ):
                raise HTTPException(
                    status_code=422, detail="Envía una imagen fija de hasta 12 megapíxeles."
                )
            oriented = ImageOps.exif_transpose(image)
            oriented.thumbnail((2000, 2000))
            rgba = oriented.convert("RGBA")
            clean_image = Image.new("RGB", rgba.size, "white")
            clean_image.paste(rgba, mask=rgba.getchannel("A"))
            with BytesIO() as output:
                clean_image.save(output, format="JPEG", quality=85)
                stored = output.getvalue()
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        raise HTTPException(
            status_code=422, detail="Adjunta un comprobante JPG o PNG que se pueda abrir."
        ) from exc

    if len(stored) > MAX_STORED_BYTES:
        raise HTTPException(status_code=413, detail="Adjunta una imagen más pequeña.")
    return stored


@router.get("")
async def get_payment(
    ad_id: uuid.UUID,
    auth: AdvertiserDependency,
    settings: AppSettings,
    session: DatabaseSession,
) -> ReceiptPaymentResponse:
    repository = AdRepository(session)
    record = await repository.get_for_owner(ad_id, auth.advertiser.id)
    if record is None:
        raise HTTPException(status_code=404, detail="Anuncio no disponible.")
    receipt = await repository.get_payment_receipt(ad_id, auth.advertiser.id)
    if record.ad.status != AdStatus.DRAFT and (
        receipt is None or receipt.status != ReceiptStatus.APPROVED
    ):
        raise HTTPException(status_code=409, detail="El anuncio ya no admite un comprobante.")
    return payment_summary(record.ad, receipt, settings)


@router.post(
    "",
    status_code=201,
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {"application/json": {"schema": ReceiptSubmission.model_json_schema()}},
        }
    },
)
async def submit_payment_receipt(
    ad_id: uuid.UUID,
    request: Request,
    auth: AdvertiserDependency,
    _csrf: CsrfDependency,
    settings: AppSettings,
    session: DatabaseSession,
) -> ReceiptPaymentResponse:
    repository = AdRepository(session)
    owner_id = auth.advertiser.id
    if await repository.get_for_owner(ad_id, owner_id) is None:
        raise HTTPException(status_code=404, detail="Anuncio no disponible.")

    submission = await read_submission(request)
    image = await run_in_threadpool(receipt_jpeg, submission.image_base64)
    ad = await repository.get_for_owner_for_update(ad_id, owner_id)
    if ad is None:
        raise HTTPException(status_code=404, detail="Anuncio no disponible.")
    if ad.status != AdStatus.DRAFT or ad.updated_at != submission.expected_updated_at:
        raise HTTPException(status_code=409, detail="El anuncio cambió. Recarga antes de enviar.")
    if await repository.has_pending_receipt(ad.id):
        raise HTTPException(status_code=409, detail="Ya hay un comprobante en revisión.")

    receipt = PaymentReceipt(
        ad_id=ad.id,
        advertiser_id=owner_id,
        ad_updated_at=ad.updated_at,
        operation_reference=submission.operation_reference,
        image=image,
        created_at=await repository.current_time(),
    )
    session.add(receipt)
    await session.commit()
    return payment_summary(ad, receipt, settings)


@router.get("/image", response_class=Response)
async def get_payment_receipt_image(
    ad_id: uuid.UUID,
    auth: AdvertiserDependency,
    session: DatabaseSession,
    receipt_id: uuid.UUID | None = None,
) -> Response:
    image = await AdRepository(session).get_payment_receipt_image(
        ad_id, auth.advertiser.id, receipt_id
    )
    if image is None:
        raise HTTPException(status_code=404, detail="Comprobante no disponible.")
    return Response(
        content=image, media_type="image/jpeg", headers={"Cache-Control": "private, no-store"}
    )
