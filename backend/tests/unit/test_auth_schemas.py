import pytest
from pydantic import ValidationError

from app.auth.profile_schemas import AdvertiserProfileUpdate
from app.auth.schemas import RegisterRequest


def test_registration_password_accepts_unicode_letters_and_decimal_digits() -> None:
    assert RegisterRequest(
        email="anunciante@example.com", password="Contraseña９"
    ).password.get_secret_value() == "Contraseña９"

    with pytest.raises(ValidationError, match="al menos un dígito"):
        RegisterRequest(email="anunciante@example.com", password="Contraseña²")


def test_public_registration_rejects_unknown_fields() -> None:
    with pytest.raises(ValidationError):
        RegisterRequest.model_validate(
            {
                "email": "anunciante@example.com",
                "password": "ClaveSegura123",
                "id": "85b4b4a3-486e-4ed0-aad2-e70a241d5706",
            }
        )


def test_profile_update_rejects_changes_to_login_email() -> None:
    with pytest.raises(ValidationError):
        AdvertiserProfileUpdate.model_validate(
            {
                "profile_name": "Cuenta normal",
                "profile_phone": None,
                "profile_contact_email": None,
                "expected_updated_at": "2026-11-27T12:00:00Z",
                "email": "otro@example.com",
            }
        )
