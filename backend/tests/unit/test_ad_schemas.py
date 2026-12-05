import uuid
from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from app.ads.models import Ad, AdCategory, SimulatedPayment
from app.ads.schemas import AdCreateRequest, AdUpdateRequest


def valid_payload() -> dict[str, object]:
    return {
        "title": "Oferta laboral regional",
        "description": "Descripción suficientemente extensa para crear el anuncio.",
        "category": AdCategory.LABORAL,
        "department_id": uuid.uuid4(),
        "province_id": uuid.uuid4(),
        "contact_name": "Equipo de selección",
        "contact_phone": "+51 (999) 123-456",
        "contact_email": "",
    }


def valid_update_payload() -> dict[str, object]:
    return {
        **valid_payload(),
        "expected_updated_at": datetime(2026, 11, 24, 12, 0, tzinfo=UTC),
    }


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("title", "1234"),
        ("title", "x" * 121),
        ("title", "     "),
        ("description", "x" * 19),
        ("description", "x" * 5001),
        ("description", " " * 30),
        ("contact_name", "   "),
        ("contact_name", "x" * 121),
        ("contact_phone", "123456"),
        ("contact_phone", "1" * 21),
        ("contact_phone", "999 ABC 123"),
        ("contact_email", "correo-invalido"),
        ("category", "OTRA"),
        ("price", "-1"),
        ("price", "12.345"),
        ("price", "100000000"),
    ],
)
def test_ad_creation_rejects_invalid_field_values(field: str, value: object) -> None:
    payload = valid_payload()
    payload[field] = value

    with pytest.raises(ValidationError) as exc_info:
        AdCreateRequest.model_validate(payload)

    assert field in {str(issue["loc"][0]) for issue in exc_info.value.errors()}


def test_ad_creation_requires_at_least_one_contact_method() -> None:
    payload = valid_payload()
    payload["contact_phone"] = ""
    payload["contact_email"] = "   "

    with pytest.raises(ValidationError) as exc_info:
        AdCreateRequest.model_validate(payload)

    assert "contact_email" in {
        str(issue["loc"][0]) for issue in exc_info.value.errors()
    }


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("title", "12345"),
        ("title", "x" * 120),
        ("description", "x" * 20),
        ("description", "x" * 5000),
        ("contact_phone", "1" * 7),
        ("contact_phone", "1" * 20),
    ],
)
def test_ad_creation_accepts_exact_field_boundaries(
    field: str,
    value: object,
) -> None:
    payload = valid_payload()
    payload[field] = value

    validated = AdCreateRequest.model_validate(payload)

    assert getattr(validated, field) == value


def test_ad_creation_accepts_email_as_only_contact_method() -> None:
    payload = valid_payload()
    payload["contact_phone"] = " "
    payload["contact_email"] = "contacto@example.com"

    validated = AdCreateRequest.model_validate(payload)

    assert validated.contact_phone is None
    assert validated.contact_email == "contacto@example.com"


def test_ad_creation_trims_text_and_normalizes_contact() -> None:
    payload = valid_payload()
    payload["title"] = "  Oferta laboral regional  "
    payload["description"] = "  Descripción suficientemente extensa para crear el anuncio.  "
    payload["contact_name"] = "  Equipo de selección  "
    payload["contact_email"] = "  CONTACTO@EXAMPLE.COM  "

    validated = AdCreateRequest.model_validate(payload)

    assert validated.title == "Oferta laboral regional"
    assert validated.description.startswith("Descripción")
    assert validated.contact_name == "Equipo de selección"
    assert validated.contact_phone == "+51999123456"
    assert validated.contact_email == "contacto@example.com"


def test_ad_update_reuses_creation_validation_and_normalization() -> None:
    payload = valid_update_payload()
    payload["title"] = "  Oferta laboral actualizada  "
    payload["description"] = (
        "  Descripción suficientemente extensa para actualizar el anuncio.  "
    )
    payload["contact_name"] = "  Equipo actualizado  "
    payload["contact_phone"] = "+51 (988) 123-456"
    payload["contact_email"] = "  ACTUALIZADO@EXAMPLE.COM  "

    validated = AdUpdateRequest.model_validate(payload)

    assert validated.title == "Oferta laboral actualizada"
    assert validated.description.startswith("Descripción")
    assert validated.contact_name == "Equipo actualizado"
    assert validated.contact_phone == "+51988123456"
    assert validated.contact_email == "actualizado@example.com"
    assert validated.expected_updated_at.tzinfo is not None


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("title", "12345"),
        ("title", "x" * 120),
        ("description", "x" * 20),
        ("description", "x" * 5000),
        ("contact_name", "x"),
        ("contact_name", "x" * 120),
        ("contact_phone", "1" * 7),
        ("contact_phone", "1" * 20),
    ],
)
def test_ad_update_accepts_the_same_exact_boundaries_as_creation(
    field: str,
    value: object,
) -> None:
    payload = valid_update_payload()
    payload[field] = value

    validated = AdUpdateRequest.model_validate(payload)

    assert getattr(validated, field) == value


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("title", "1234"),
        ("description", "demasiado corta"),
        ("contact_name", "   "),
        ("contact_phone", "123456"),
        ("contact_email", "correo-invalido"),
        ("category", "NO_EXISTE"),
    ],
)
def test_ad_update_rejects_the_same_invalid_values_as_creation(
    field: str,
    value: object,
) -> None:
    payload = valid_update_payload()
    payload[field] = value

    with pytest.raises(ValidationError) as exc_info:
        AdUpdateRequest.model_validate(payload)

    assert field in {str(issue["loc"][0]) for issue in exc_info.value.errors()}


def test_ad_update_requires_a_timezone_aware_version() -> None:
    payload = valid_update_payload()
    payload["expected_updated_at"] = datetime(2026, 11, 24, 12, 0)

    with pytest.raises(ValidationError) as exc_info:
        AdUpdateRequest.model_validate(payload)

    assert "expected_updated_at" in {
        str(issue["loc"][0]) for issue in exc_info.value.errors()
    }


def test_ad_update_requires_at_least_one_contact_method() -> None:
    payload = valid_update_payload()
    payload["contact_phone"] = ""
    payload["contact_email"] = " "

    with pytest.raises(ValidationError) as exc_info:
        AdUpdateRequest.model_validate(payload)

    assert "contact_email" in {
        str(issue["loc"][0]) for issue in exc_info.value.errors()
    }


@pytest.mark.parametrize(
    "field",
    ["id", "owner_advertiser_id", "source", "status", "created_at"],
)
def test_ad_update_rejects_immutable_fields(field: str) -> None:
    payload = valid_update_payload()
    payload[field] = "client-controlled"

    with pytest.raises(ValidationError) as exc_info:
        AdUpdateRequest.model_validate(payload)

    assert field in {str(issue["loc"][0]) for issue in exc_info.value.errors()}


def test_hu04_model_metadata_fixes_payment_values_and_decision_states() -> None:
    ad_columns = Ad.__table__.columns
    payment_columns = SimulatedPayment.__table__.columns
    checks = {
        str(constraint.sqltext)
        for constraint in SimulatedPayment.__table__.constraints
        if hasattr(constraint, "sqltext")
    }

    assert ad_columns["published_at"].nullable is True
    assert str(payment_columns["amount"].type) == "NUMERIC(5, 2)"
    assert str(payment_columns["currency"].type) == "VARCHAR(3)"
    assert str(payment_columns["status"].type) == "VARCHAR(16)"
    assert "amount = 5.00" in checks
    assert "currency = 'PEN'" in checks
    assert "status IN ('PENDING', 'CONFIRMED', 'CANCELLED')" in checks
    assert any("decided_at IS NULL" in check for check in checks)
