from app.main import app


def test_advertiser_withdrawal_contract_is_protected_and_audited() -> None:
    schema = app.openapi()
    operation = schema["paths"]["/api/v1/advertiser/ads/{ad_id}/withdraw"]["post"]
    private_ad = schema["components"]["schemas"]["PrivateAdResponse"]

    assert set(operation["responses"]) >= {"200", "401", "403", "404", "409", "422"}
    assert "requestBody" not in operation
    assert "withdrawn_at" in private_ad["properties"]
