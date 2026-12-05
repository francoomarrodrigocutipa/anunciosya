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
    computed_field,
    field_validator,
    model_validator,
)

from app.auth.models import Advertiser, ContactKind

_PHONE_ALLOWED = re.compile(r"^\+?[\d\s()-]+$")


def normalize_phone(value: str) -> str:
    if not _PHONE_ALLOWED.fullmatch(value):
        raise ValueError(
            "El teléfono solo admite dígitos, espacios, paréntesis, guiones "
            "y un prefijo internacional."
        )
    digits = "".join(character for character in value if character.isdigit())
    if not 7 <= len(digits) <= 20:
        raise ValueError("El teléfono debe contener entre 7 y 20 dígitos.")
    return f"+{digits}" if value.startswith("+") else digits


class AdvertiserProfileNameUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", validate_default=True)

    profile_name: str = Field(min_length=1, max_length=120)
    expected_updated_at: datetime

    @field_validator("profile_name", mode="before")
    @classmethod
    def trim_profile_name(cls, value: Any) -> Any:
        return value.strip() if isinstance(value, str) else value

    @field_validator("expected_updated_at")
    @classmethod
    def require_timezone(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("La versión del perfil debe incluir zona horaria.")
        return value


class AdvertiserProfileUpdate(AdvertiserProfileNameUpdate):
    profile_phone: str | None
    profile_contact_email: EmailStr | None = Field(max_length=320)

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
        return normalize_phone(value) if value is not None else None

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


class ContactCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    phone: str | None = Field(default=None, max_length=32)
    email: EmailStr | None = Field(default=None, max_length=320)

    @model_validator(mode="before")
    @classmethod
    def convert_single_channel(cls, data: Any) -> Any:
        if isinstance(data, dict) and data.keys() == {"kind", "value"}:
            if data["kind"] == ContactKind.PHONE:
                return {"phone": data["value"]}
            if data["kind"] == ContactKind.EMAIL:
                return {"email": data["value"]}
        return data

    @field_validator("phone", "email", mode="before")
    @classmethod
    def empty_optional_text_to_none(cls, value: Any) -> Any:
        return AdvertiserProfileUpdate.empty_optional_text_to_none(value)

    @field_validator("phone")
    @classmethod
    def normalize_contact_phone(cls, value: str | None) -> str | None:
        return normalize_phone(value) if value is not None else None

    @field_validator("email")
    @classmethod
    def normalize_contact_email(cls, value: str | None) -> str | None:
        return value.lower() if value is not None else None

    @model_validator(mode="after")
    def require_channel(self) -> "ContactCreate":
        if not (self.phone or self.email):
            raise ValueError("Indica un teléfono o correo electrónico.")
        return self


class SavedContactResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    phone: str | None
    email: str | None

    @computed_field
    @property
    def kind(self) -> ContactKind:
        return ContactKind.PHONE if self.phone is not None else ContactKind.EMAIL

    @computed_field
    @property
    def value(self) -> str:
        return self.phone or self.email or ""


class ContactListResponse(BaseModel):
    items: list[SavedContactResponse]
    profile_name: str | None
    updated_at: datetime


class ContactCreateResponse(ContactListResponse):
    contact_id: uuid.UUID


class AdvertiserProfileResponse(BaseModel):
    id: uuid.UUID
    login_email: EmailStr
    google_linked: bool
    profile_name: str | None
    profile_phone: str | None
    profile_contact_email: EmailStr | None
    updated_at: datetime

    @classmethod
    def from_advertiser(cls, advertiser: Advertiser) -> "AdvertiserProfileResponse":
        return cls(
            id=advertiser.id,
            login_email=advertiser.email,
            google_linked=advertiser.google_subject is not None,
            profile_name=advertiser.profile_name,
            profile_phone=advertiser.profile_phone,
            profile_contact_email=advertiser.profile_contact_email,
            updated_at=advertiser.updated_at,
        )
