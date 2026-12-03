from app.main import app


def test_private_ad_contract_exposes_expiration_without_changing_public_contract() -> None:
    schema = app.openapi()
    private = schema["components"]["schemas"]["PrivateAdResponse"]
    public_summary = schema["components"]["schemas"]["PublicAdSummaryResponse"]
    public_detail = schema["components"]["schemas"]["PublicAdDetailResponse"]

    assert {"expires_at", "remaining_days", "expiry_status"} <= set(
        private["properties"]
    )
    assert {"expires_at", "remaining_days", "expiry_status"}.isdisjoint(
        public_summary["properties"]
    )
    assert {"expires_at", "remaining_days", "expiry_status"}.isdisjoint(
        public_detail["properties"]
    )


def test_expiration_summary_contract_is_private_and_non_negative() -> None:
    schema = app.openapi()
    operation = schema["paths"]["/api/v1/advertiser/ads/expiration-summary"]["get"]
    response_ref = operation["responses"]["200"]["content"]["application/json"]["schema"][
        "$ref"
    ]
    response = schema["components"]["schemas"][response_ref.rsplit("/", 1)[-1]]

    assert "401" in operation["responses"]
    assert set(response["required"]) == {"active", "expiring_soon", "expired"}
    assert all(
        response["properties"][field]["minimum"] == 0
        for field in response["required"]
    )
