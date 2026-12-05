from httpx import AsyncClient

from app.auth.dependencies import CSRF_COOKIE, CSRF_HEADER

ACCOUNT = {
    "email": "perfil-contract@example.com",
    "password": "ClaveSegura123",
}


async def authenticate(client: AsyncClient) -> None:
    assert (await client.post("/api/v1/auth/register", json=ACCOUNT)).status_code == 201
    assert (await client.post("/api/v1/auth/login", json=ACCOUNT)).status_code == 200


def csrf_headers(client: AsyncClient) -> dict[str, str]:
    token = client.cookies.get(CSRF_COOKIE)
    assert token is not None
    return {CSRF_HEADER: token}


async def test_profile_read_contract_exposes_only_safe_account_data(
    api_client: AsyncClient,
) -> None:
    await authenticate(api_client)

    response = await api_client.get("/api/v1/advertiser/profile")

    assert response.status_code == 200
    assert set(response.json()) == {
        "id",
        "login_email",
        "google_linked",
        "profile_name",
        "profile_phone",
        "profile_contact_email",
        "updated_at",
    }
    assert response.json()["login_email"] == ACCOUNT["email"]
    assert response.json()["google_linked"] is False
    assert response.json()["profile_name"] is None
    assert "password" not in response.text
    assert "token" not in response.text


async def test_profile_update_contract_returns_updated_representation(
    api_client: AsyncClient,
) -> None:
    await authenticate(api_client)
    current = (await api_client.get("/api/v1/advertiser/profile")).json()

    response = await api_client.put(
        "/api/v1/advertiser/profile",
        json={
            "profile_name": "Negocio del Norte",
            "profile_phone": "+51 999-123-456",
            "profile_contact_email": "",
            "expected_updated_at": current["updated_at"],
        },
        headers=csrf_headers(api_client),
    )

    assert response.status_code == 200
    assert response.json()["profile_name"] == "Negocio del Norte"
    assert response.json()["profile_phone"] == "+51999123456"
    assert response.json()["profile_contact_email"] is None
    assert response.json()["login_email"] == ACCOUNT["email"]


async def test_profile_contract_requires_authentication_and_csrf(
    api_client: AsyncClient,
) -> None:
    anonymous_get = await api_client.get("/api/v1/advertiser/profile")
    anonymous_put = await api_client.put("/api/v1/advertiser/profile", json={})
    assert anonymous_get.status_code == 401
    assert anonymous_put.status_code == 401

    await authenticate(api_client)
    missing_csrf = await api_client.put("/api/v1/advertiser/profile", json={})
    assert missing_csrf.status_code == 403
