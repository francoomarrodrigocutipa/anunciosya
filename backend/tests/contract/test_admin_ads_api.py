from app.main import app


def test_admin_ad_contract_exposes_protected_operations() -> None:
    schema = app.openapi()
    paths = schema["paths"]

    assert "/api/v1/admin/ads" in paths
    assert "/api/v1/admin/ads/{ad_id}" in paths
    listing = paths["/api/v1/admin/ads"]["get"]
    detail = paths["/api/v1/admin/ads/{ad_id}"]["get"]
    retire = paths["/api/v1/admin/ads/{ad_id}/retire"]["post"]
    assert set(listing["responses"]) >= {"200", "401", "403", "422"}
    assert set(detail["responses"]) >= {"200", "401", "403", "404", "422"}
    assert set(retire["responses"]) >= {"200", "401", "403", "404", "409", "422"}


def test_retire_request_forbids_client_controlled_audit_fields() -> None:
    schema = app.openapi()
    request = schema["components"]["schemas"]["RetireAdRequest"]

    assert request["additionalProperties"] is False
    assert set(request["properties"]) == {"reason"}
    assert request["properties"]["reason"]["maxLength"] == 1000
