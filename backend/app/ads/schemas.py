import re
import uuid
from datetime import datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    ValidationInfo,
    field_validator,
)

from app.ads.expiration import AdExpiryStatus, expiration_for
from app.ads.models import (
    Ad,
    AdCategory,
    AdSource,
    AdStatus,
    PaymentStatus,
    ReceiptStatus,
    SimulatedPayment,
)

_PHONE_ALLOWED = re.compile(r"^\+?[\d\s()-]+$")


class AdCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", validate_default=True)

    title: str = Field(min_length=5, max_length=120)
    description: str = Field(min_length=20, max_length=5000)
    category: AdCategory
    price: Decimal | None = Field(
        default=None, ge=0, le=Decimal("99999999.99"), decimal_places=2,
        description="Importe anunciado en soles (PEN).",
    )
    department_id: uuid.UUID
    province_id: uuid.UUID
    contact_name: str = Field(min_length=1, max_length=120)
    contact_phone: str | None = None
    contact_email: EmailStr | None = None

    @field_validator("title", "description", "contact_name", mode="before")
    @classmethod
    def trim_required_text(cls, value: Any) -> Any:
        return value.strip() if isinstance(value, str) else value

    @field_validator("contact_phone", "contact_email", mode="before")
    @classmethod
    def empty_optional_text_to_none(cls, value: Any) -> Any:
        if isinstance(value, str):
            value = value.strip()
            return value or None
        return value

    @field_validator("contact_phone")
    @classmethod
    def validate_and_normalize_phone(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if not _PHONE_ALLOWED.fullmatch(value):
            raise ValueError(
                "El teléfono solo admite dígitos, espacios, paréntesis, guiones "
                "y un prefijo internacional."
            )
        digits = "".join(character for character in value if character.isdigit())
        if not 7 <= len(digits) <= 20:
            raise ValueError("El teléfono debe contener entre 7 y 20 dígitos.")
        return f"+{digits}" if value.startswith("+") else digits

    @field_validator("contact_email")
    @classmethod
    def normalize_and_require_contact(
        cls,
        value: EmailStr | None,
        info: ValidationInfo,
    ) -> str | None:
        if value is None and info.data.get("contact_phone") is None:
            raise ValueError("Indica un teléfono o correo electrónico.")
        return str(value).lower() if value is not None else None


class AdUpdateRequest(AdCreateRequest):
    expected_updated_at: datetime

    @field_validator("expected_updated_at")
    @classmethod
    def require_timezone(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("La versión del anuncio debe incluir zona horaria.")
        return value


class LocationSummary(BaseModel):
    id: uuid.UUID
    name: str


class PrivateAdResponse(BaseModel):
    id: uuid.UUID
    source: AdSource
    status: AdStatus
    title: str
    description: str
    category: AdCategory
    price: Decimal | None
    department: LocationSummary
    province: LocationSummary
    contact_name: str
    contact_phone: str | None
    contact_email: str | None
    created_at: datetime
    updated_at: datetime
    published_at: datetime | None
    expires_at: datetime | None
    remaining_days: int | None
    expiry_status: AdExpiryStatus
    withdrawn_at: datetime | None
    payment_in_review: bool
    payment_status: ReceiptStatus | None
    payment_rejection_reason: str | None

    @classmethod
    def from_record(cls, record: Any) -> "PrivateAdResponse":
        ad = record.ad
        expiration = expiration_for(ad, record.as_of)
        return cls(
            id=ad.id,
            source=ad.source,
            status=ad.status,
            title=ad.title,
            description=ad.description,
            category=ad.category,
            price=ad.price,
            department=LocationSummary(
                id=ad.department_id,
                name=record.department_name,
            ),
            province=LocationSummary(
                id=ad.province_id,
                name=record.province_name,
            ),
            contact_name=ad.contact_name,
            contact_phone=ad.contact_phone,
            contact_email=ad.contact_email,
            created_at=ad.created_at,
            updated_at=ad.updated_at,
            published_at=ad.published_at,
            expires_at=ad.expires_at,
            remaining_days=expiration.remaining_days,
            expiry_status=expiration.status,
            withdrawn_at=ad.withdrawn_at,
            payment_in_review=(
                ad.status == AdStatus.DRAFT and record.payment_status == ReceiptStatus.PENDING
            ),
            payment_status=record.payment_status,
            payment_rejection_reason=record.payment_rejection_reason,
        )


class PrivateAdListResponse(BaseModel):
    items: list[PrivateAdResponse]
    page: int
    page_size: int
    total_items: int
    total_pages: int


class ExpirationSummaryResponse(BaseModel):
    active: int = Field(ge=0)
    expiring_soon: int = Field(ge=0)
    expired: int = Field(ge=0)


DEMONSTRATION_NOTICE = "Demostración: no se realizará ningún cobro real."


class PaymentAdSummary(BaseModel):
    id: uuid.UUID
    title: str
    updated_at: datetime

    @classmethod
    def from_ad(cls, ad: Ad) -> "PaymentAdSummary":
        return cls(id=ad.id, title=ad.title, updated_at=ad.updated_at)


class PaymentSimulationResponse(BaseModel):
    id: uuid.UUID
    ad_id: uuid.UUID
    amount: float
    currency: Literal["PEN"]
    status: PaymentStatus
    created_at: datetime
    decided_at: datetime | None
    demonstration_notice: Literal[
        "Demostración: no se realizará ningún cobro real."
    ] = DEMONSTRATION_NOTICE
    ad: PaymentAdSummary

    @classmethod
    def from_entities(
        cls,
        payment: SimulatedPayment,
        ad: Ad,
    ) -> "PaymentSimulationResponse":
        return cls(
            id=payment.id,
            ad_id=payment.ad_id,
            amount=float(payment.amount),
            currency="PEN",
            status=payment.status,
            created_at=payment.created_at,
            decided_at=payment.decided_at,
            ad=PaymentAdSummary.from_ad(ad),
        )


class ActivationResponse(BaseModel):
    payment: PaymentSimulationResponse
    ad: PrivateAdResponse


class PublicAdSummaryResponse(BaseModel):
    id: uuid.UUID
    title: str
    category: AdCategory
    price: Decimal | None
    department: LocationSummary
    province: LocationSummary
    created_at: datetime

    @classmethod
    def from_record(cls, record: Any) -> "PublicAdSummaryResponse":
        ad = record.ad
        return cls(
            id=ad.id,
            title=ad.title,
            category=ad.category,
            price=ad.price,
            department=LocationSummary(
                id=ad.department_id,
                name=record.department_name,
            ),
            province=LocationSummary(
                id=ad.province_id,
                name=record.province_name,
            ),
            created_at=ad.created_at,
        )


class PublicAdListResponse(BaseModel):
    items: list[PublicAdSummaryResponse]
    page: int
    page_size: int
    total_items: int
    total_pages: int


class PublicAdDetailResponse(BaseModel):
    id: uuid.UUID
    title: str
    description: str
    category: AdCategory
    price: Decimal | None
    department: LocationSummary
    province: LocationSummary
    contact_name: str
    contact_phone: str | None = None
    contact_email: str | None = None
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_record(cls, record: Any) -> "PublicAdDetailResponse":
        ad = record.ad
        return cls(
            id=ad.id,
            title=ad.title,
            description=ad.description,
            category=ad.category,
            price=ad.price,
            department=LocationSummary(
                id=ad.department_id,
                name=record.department_name,
            ),
            province=LocationSummary(
                id=ad.province_id,
                name=record.province_name,
            ),
            contact_name=ad.contact_name,
            contact_phone=ad.contact_phone,
            contact_email=ad.contact_email,
            created_at=ad.created_at,
            updated_at=ad.updated_at,
        )
