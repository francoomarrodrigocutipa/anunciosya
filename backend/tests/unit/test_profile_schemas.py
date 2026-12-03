from datetime import UTC, datetime

import pytest
from pydantic import ValidationError
from sqlalchemy import String

from app.auth.models import Advertiser
from app.auth.profile_schemas import AdvertiserProfileUpdate


def valid_payload() -> dict[str, object]:
    return {
        "profile_name": "Comercial Regional",
        "profile_phone": "+51 (999) 123-456",
        "profile_contact_email": " CONTACTO@EXAMPLE.COM ",
        "expected_updated_at": datetime.now(UTC),
    }


def test_advertiser_profile_columns_are_nullable_and_bounded() -> None:
    columns = Advertiser.__table__.columns

    assert isinstance(columns.profile_name.type, String)
    assert columns.profile_name.type.length == 120
    assert columns.profile_name.nullable is True
    assert isinstance(columns.profile_phone.type, String)
    assert columns.profile_phone.type.length == 32
    assert columns.profile_phone.nullable is True
    assert isinstance(columns.profile_contact_email.type, String)
    assert columns.profile_contact_email.type.length == 320
    assert columns.profile_contact_email.nullable is True
    assert columns.email.nullable is False
    assert columns.updated_at.nullable is False


def test_profile_update_normalizes_name_phone_and_email() -> None:
    profile = AdvertiserProfileUpdate.model_validate(
        {
            **valid_payload(),
            "profile_name": "  Comercial Regional  ",
        }
    )

    assert profile.profile_name == "Comercial Regional"
    assert profile.profile_phone == "+51999123456"
    assert profile.profile_contact_email == "contacto@example.com"


@pytest.mark.parametrize("name", ["", "   ", "x" * 121])
def test_profile_update_rejects_invalid_name(name: str) -> None:
    with pytest.raises(ValidationError) as exc_info:
        AdvertiserProfileUpdate.model_validate(
            {**valid_payload(), "profile_name": name}
        )

    assert "profile_name" in str(exc_info.value)


@pytest.mark.parametrize(
    "phone",
    ["123456", "1" * 21, "999.ABC.123"],
)
def test_profile_update_rejects_invalid_phone(phone: str) -> None:
    with pytest.raises(ValidationError) as exc_info:
        AdvertiserProfileUpdate.model_validate(
            {**valid_payload(), "profile_phone": phone}
        )

    assert "profile_phone" in str(exc_info.value)


def test_profile_update_requires_one_contact_method() -> None:
    with pytest.raises(ValidationError) as exc_info:
        AdvertiserProfileUpdate.model_validate(
            {
                **valid_payload(),
                "profile_phone": "",
                "profile_contact_email": "",
            }
        )

    assert "profile_contact_email" in str(exc_info.value)


def test_profile_update_rejects_invalid_email_and_naive_version() -> None:
    with pytest.raises(ValidationError) as email_error:
        AdvertiserProfileUpdate.model_validate(
            {**valid_payload(), "profile_contact_email": "correo-invalido"}
        )
    with pytest.raises(ValidationError) as version_error:
        AdvertiserProfileUpdate.model_validate(
            {
                **valid_payload(),
                "expected_updated_at": datetime.now(),
            }
        )

    assert "profile_contact_email" in str(email_error.value)
    assert "expected_updated_at" in str(version_error.value)


def test_profile_update_rejects_contact_email_over_storage_limit() -> None:
    local_part = "a" * 310
    with pytest.raises(ValidationError) as exc_info:
        AdvertiserProfileUpdate.model_validate(
            {
                **valid_payload(),
                "profile_contact_email": f"{local_part}@example.com",
            }
        )

    assert "profile_contact_email" in str(exc_info.value)


@pytest.mark.parametrize(
    "protected_field",
    ["email", "login_email", "id", "advertiser_id", "password_hash"],
)
def test_profile_update_rejects_protected_fields(protected_field: str) -> None:
    with pytest.raises(ValidationError):
        AdvertiserProfileUpdate.model_validate(
            {**valid_payload(), protected_field: "altered"}
        )
