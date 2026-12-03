import pytest
from pydantic import ValidationError

from app.ads.schemas import RetireAdRequest
from app.main import app


@pytest.mark.parametrize("reason", ["", "   ", "x" * 1001])
def test_retirement_reason_rejects_invalid_lengths(reason: str) -> None:
    with pytest.raises(ValidationError):
        RetireAdRequest(reason=reason)


def test_retirement_reason_is_trimmed_and_forbids_audit_fields() -> None:
    payload = RetireAdRequest(reason="  Contenido engañoso.  ")
    assert payload.reason == "Contenido engañoso."

    with pytest.raises(ValidationError):
        RetireAdRequest.model_validate(
            {
                "reason": "Contenido engañoso.",
                "retired_by_administrator_id": "85b4b4a3-486e-4ed0-aad2-e70a241d5706",
            }
        )


def test_admin_filter_contract_limits_query_and_page_size() -> None:
    operation = app.openapi()["paths"]["/api/v1/admin/ads"]["get"]
    parameters = {
        parameter["name"]: parameter["schema"]
        for parameter in operation["parameters"]
    }

    query_string = next(
        option
        for option in parameters["q"]["anyOf"]
        if option.get("type") == "string"
    )
    assert query_string["maxLength"] == 120
    assert parameters["page"]["minimum"] == 1
    assert parameters["page_size"]["minimum"] == 1
    assert parameters["page_size"]["maximum"] == 20
