from app.main import app


def test_payment_simulation_contract_exposes_protected_operations() -> None:
    schema = app.openapi()
    paths = schema["paths"]
    begin = paths["/api/v1/advertiser/ads/{ad_id}/payment-simulations"]["post"]
    confirm = paths[
        "/api/v1/advertiser/ads/{ad_id}/payment-simulations/{payment_id}/confirm"
    ]["post"]
    cancel = paths[
        "/api/v1/advertiser/ads/{ad_id}/payment-simulations/{payment_id}/cancel"
    ]["post"]

    assert set(begin["responses"]) >= {"200", "201", "401", "403", "404", "409", "422"}
    assert set(confirm["responses"]) >= {"200", "401", "403", "404", "409", "422"}
    assert set(cancel["responses"]) >= {"200", "401", "403", "404", "409", "422"}
    assert "requestBody" not in begin
    assert "requestBody" not in confirm
    assert "requestBody" not in cancel


def test_payment_response_contract_contains_only_demonstration_data() -> None:
    schema = app.openapi()
    properties = schema["components"]["schemas"]["PaymentSimulationResponse"][
        "properties"
    ]

    assert {
        "id",
        "ad_id",
        "amount",
        "currency",
        "status",
        "created_at",
        "decided_at",
        "demonstration_notice",
        "ad",
    } == set(properties)
    assert properties["currency"]["const"] == "PEN"
    assert properties["demonstration_notice"]["default"] == (
        "Demostración: no se realizará ningún cobro real."
    )
    assert {
        "card",
        "account",
        "wallet_phone",
        "authorization_code",
        "receipt",
    }.isdisjoint(properties)
