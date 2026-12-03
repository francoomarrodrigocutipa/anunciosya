import uuid

from pydantic import BaseModel, ConfigDict, EmailStr, SecretStr, field_validator

from app.auth.models import AccountRole


class RegisterRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: SecretStr

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: SecretStr) -> SecretStr:
        password = value.get_secret_value()
        if not 8 <= len(password) <= 128:
            raise ValueError("La contraseña debe tener entre 8 y 128 caracteres.")
        if not any(character.isalpha() for character in password):
            raise ValueError("La contraseña debe incluir al menos una letra.")
        if not any(character.isdigit() for character in password):
            raise ValueError("La contraseña debe incluir al menos un número.")
        return value


class LoginRequest(BaseModel):
    email: EmailStr
    password: SecretStr


class AdvertiserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: EmailStr
    role: AccountRole
