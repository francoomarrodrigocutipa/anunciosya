import re
import uuid
from datetime import datetime
from typing import Any

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    ValidationInfo,
    field_validator,
)

from app.auth.models import Advertiser

_PHONE_ALLOWED = re.compile(r"^\+?[\d\s()-]+$")


class AdvertiserProfileUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", validate_default=True)

    profile_name: str = Field(min_length=1, max_length=120)
    profile_phone: str | None
    profile_contact_email: EmailStr | None = Field(max_length=320)
    expected_updated_at: datetime

    @field_validator("profile_name", mode="before")
    @classmethod
    def trim_profile_name(cls, value: Any) -> Any:
        return value.strip() if isinstance(value, str) else value

    @field_validator("profile_phone", "profile_contact_email", mode="before")
    @classmethod
    def empty_optional_text_to_none(cls, value: Any) -> Any:
        if isinstance(value, str):
            value = value.strip()
            return value or None
        return value

    @field_validator("profile_phone")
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

    @field_validator("profile_contact_email")
    @classmethod
    def normalize_and_require_contact(
        cls,
        value: EmailStr | None,
        info: ValidationInfo,
    ) -> str | None:
        if value is None and info.data.get("profile_phone") is None:
            raise ValueError("Indica un teléfono o correo electrónico.")
        return str(value).lower() if value is not None else None

    @field_validator("expected_updated_at")
    @classmethod
    def require_timezone(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("La versión del perfil debe incluir zona horaria.")
        return value


class AdvertiserProfileResponse(BaseModel):
    id: uuid.UUID
    login_email: EmailStr
    profile_name: str | None
    profile_phone: str | None
    profile_contact_email: EmailStr | None
    updated_at: datetime

    @classmethod
    def from_advertiser(cls, advertiser: Advertiser) -> "AdvertiserProfileResponse":
        return cls(
            id=advertiser.id,
            login_email=advertiser.email,
            profile_name=advertiser.profile_name,
            profile_phone=advertiser.profile_phone,
            profile_contact_email=advertiser.profile_contact_email,
            updated_at=advertiser.updated_at,
        )
