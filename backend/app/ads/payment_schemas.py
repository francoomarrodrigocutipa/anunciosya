import uuid
from datetime import date, datetime
from typing import Literal
from unicodedata import normalize

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.ads.models import ReceiptStatus


def validate_operation_reference(value: str) -> str:
    reference = value.strip()
    if not 1 <= len(reference) <= 64 or not reference.isprintable():
        raise ValueError("Indica un número de operación de 1 a 64 caracteres.")
    return reference


def reference_key(reference: str) -> str:
    return normalize("NFC", reference.strip().casefold())


class ReceiptSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    operation_reference: str
    created_at: datetime
    status: ReceiptStatus
    decided_at: datetime | None
    rejection_reason: str | None


class PaymentReview(ReceiptSummary):
    ad_id: uuid.UUID
    ad_title: str
    advertiser_email: str
    amount: Literal[5] = 5
    currency: Literal["PEN"] = "PEN"
    reviewer_id: uuid.UUID | None
    verified_payment_date: date | None
    verified_reference: str | None


class PaymentReviewPage(BaseModel):
    items: list[PaymentReview]
    page: int
    total_pages: int
    total_items: int


class ApprovePayment(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["APPROVED"]
    verified_reference: str
    verified_payment_date: date

    @field_validator("verified_reference")
    @classmethod
    def normalize_reference(cls, value: str) -> str:
        return validate_operation_reference(value)


class RejectPayment(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    status: Literal["REJECTED"]
    reason: str = Field(min_length=1, max_length=500)

    @field_validator("reason")
    @classmethod
    def require_readable_reason(cls, value: str) -> str:
        if not value.replace("\n", "").replace("\r", "").isprintable():
            raise ValueError("Escribe un motivo legible.")
        return value
