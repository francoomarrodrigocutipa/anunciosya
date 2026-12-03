from app.main import app


def test_authenticated_account_contract_exposes_server_role() -> None:
    schema = app.openapi()
    response = schema["components"]["schemas"]["AdvertiserResponse"]

    assert "role" in response["required"]
    role_schema = schema["components"]["schemas"]["AccountRole"]
    assert response["properties"]["role"]["$ref"].endswith("/AccountRole")
    assert set(role_schema["enum"]) == {"ADVERTISER", "ADMIN"}


def test_registration_contract_forbids_role_and_admin_routes_report_access_errors() -> None:
    schema = app.openapi()
    registration = schema["components"]["schemas"]["RegisterRequest"]
    listing = schema["paths"]["/api/v1/admin/ads"]["get"]
    retirement = schema["paths"]["/api/v1/admin/ads/{ad_id}/retire"]["post"]

    assert registration["additionalProperties"] is False
    assert "role" not in registration["properties"]
    assert set(listing["responses"]) >= {"401", "403"}
    assert set(retirement["responses"]) >= {"401", "403"}
