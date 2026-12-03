import pytest
from pydantic import ValidationError

from app.auth.models import AccountRole
from app.auth.profile_schemas import AdvertiserProfileUpdate
from app.auth.schemas import AdvertiserResponse, RegisterRequest


def test_public_registration_forbids_role_assignment() -> None:
    with pytest.raises(ValidationError):
        RegisterRequest.model_validate(
            {
                "email": "attacker@example.com",
                "password": "ClaveSegura123",
                "role": "ADMIN",
            }
        )


def test_profile_update_forbids_role_assignment() -> None:
    with pytest.raises(ValidationError):
        AdvertiserProfileUpdate.model_validate(
            {
                "profile_name": "Cuenta normal",
                "profile_phone": None,
                "profile_contact_email": None,
                "expected_updated_at": "2026-11-27T12:00:00Z",
                "role": "ADMIN",
            }
        )


def test_authenticated_response_reports_server_role() -> None:
    response = AdvertiserResponse(
        id="85b4b4a3-486e-4ed0-aad2-e70a241d5706",
        email="admin@example.com",
        role=AccountRole.ADMIN,
    )

    assert response.role == AccountRole.ADMIN
