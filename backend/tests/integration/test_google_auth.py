from urllib.parse import parse_qs, urlsplit
from uuid import UUID

import pytest
from httpx import AsyncClient

from app.auth.dependencies import CSRF_COOKIE, CSRF_HEADER
from app.auth.google import GoogleAttempt, GoogleIdentity, GoogleOAuth
from app.core.config import Settings, get_settings
from app.main import app

ORIGIN = "http://127.0.0.1:5173"
CALLBACK = "/api/v1/auth/google/callback"
GOOGLE_EMAIL = "cuenta-google@example.com"
GOOGLE_SUBJECT = "google-user-id-123"
PASSWORD_ACCOUNT = {"email": GOOGLE_EMAIL, "password": "ClaveSegura123"}


@pytest.fixture
def google_enabled(api_client: AsyncClient, monkeypatch: pytest.MonkeyPatch) -> None:
    settings = Settings(
        google_client_id="test-client.apps.googleusercontent.com",
        google_client_secret="test-secret",
        google_redirect_uri=f"http://127.0.0.1:8000{CALLBACK}",
        google_frontend_origin=ORIGIN,
    )
    app.dependency_overrides[get_settings] = lambda: settings

    async def exchange(
        _oauth: GoogleOAuth, code: str, _attempt: GoogleAttempt
    ) -> GoogleIdentity:
        assert code == "google-code"
        return GoogleIdentity(GOOGLE_SUBJECT, GOOGLE_EMAIL)

    monkeypatch.setattr(GoogleOAuth, "exchange", exchange)


async def start(client: AsyncClient, action: str) -> str:
    headers = {"Origin": ORIGIN}
    csrf = client.cookies.get(CSRF_COOKIE)
    if csrf is not None:
        headers[CSRF_HEADER] = csrf
    response = await client.post(
        "/api/v1/auth/google/start", json={"action": action}, headers=headers
    )
    assert response.status_code == 200
    assert "HttpOnly" in response.headers["set-cookie"]
    url = urlsplit(response.json()["authorization_url"])
    assert url.hostname == "accounts.google.com"
    query = parse_qs(url.query)
    assert query["scope"] == ["openid email"]
    assert query["code_challenge_method"] == ["S256"]
    assert query["prompt"] == ["select_account"]
    return query["state"][0]


async def test_google_registers_then_signs_in_to_the_same_account(
    api_client: AsyncClient, google_enabled: None
) -> None:
    assert (await api_client.get("/api/v1/auth/google/status")).json() == {"enabled": True}
    state = await start(api_client, "register")
    callback = await api_client.get(CALLBACK, params={"state": state, "code": "google-code"})
    assert callback.status_code == 303
    assert callback.headers["location"] == f"{ORIGIN}/anunciante/panel"
    assert callback.headers["cache-control"] == "no-store"
    assert api_client.cookies.get("anunciosya_google") is None

    current = (await api_client.get("/api/v1/auth/me")).json()
    assert current["email"] == GOOGLE_EMAIL
    assert (await api_client.get("/api/v1/advertiser/profile")).json()["google_linked"] is True
    csrf = api_client.cookies.get(CSRF_COOKIE)
    assert csrf is not None
    assert (
        await api_client.post("/api/v1/auth/logout", headers={CSRF_HEADER: csrf})
    ).status_code == 204
    assert (await api_client.post("/api/v1/auth/login", json=PASSWORD_ACCOUNT)).status_code == 401

    state = await start(api_client, "login")
    await api_client.get(CALLBACK, params={"state": state, "code": "google-code"})
    assert (await api_client.get("/api/v1/auth/me")).json() == current


async def test_google_requires_explicit_linking_for_existing_password_account(
    api_client: AsyncClient, google_enabled: None
) -> None:
    registered = await api_client.post("/api/v1/auth/register", json=PASSWORD_ACCOUNT)
    state = await start(api_client, "login")
    callback = await api_client.get(CALLBACK, params={"state": state, "code": "google-code"})
    assert callback.headers["location"] == f"{ORIGIN}/iniciar-sesion?google=existing_account"
    assert (await api_client.get("/api/v1/auth/me")).status_code == 401

    assert (await api_client.post("/api/v1/auth/login", json=PASSWORD_ACCOUNT)).status_code == 200
    missing_csrf = await api_client.post(
        "/api/v1/auth/google/start", json={"action": "link"}, headers={"Origin": ORIGIN}
    )
    assert missing_csrf.status_code == 403

    state = await start(api_client, "link")
    await api_client.post("/api/v1/auth/login", json=PASSWORD_ACCOUNT)
    old_session = await api_client.get(CALLBACK, params={"state": state, "code": "google-code"})
    assert old_session.headers["location"] == f"{ORIGIN}/anunciante/perfil?google=session_changed"
    assert (await api_client.get("/api/v1/advertiser/profile")).json()["google_linked"] is False

    state = await start(api_client, "link")
    linked = await api_client.get(CALLBACK, params={"state": state, "code": "google-code"})
    assert linked.headers["location"] == f"{ORIGIN}/anunciante/perfil?google=linked"
    assert (await api_client.get("/api/v1/advertiser/profile")).json()["google_linked"] is True
    assert (await api_client.post("/api/v1/auth/login", json=PASSWORD_ACCOUNT)).status_code == 200

    state = await start(api_client, "login")
    await api_client.get(CALLBACK, params={"state": state, "code": "google-code"})
    assert (await api_client.get("/api/v1/auth/me")).json()["id"] == registered.json()["id"]


async def test_google_rejects_invalid_state_and_handles_cancellation(
    api_client: AsyncClient, google_enabled: None
) -> None:
    cross_origin = await api_client.post(
        "/api/v1/auth/google/start",
        json={"action": "register"},
        headers={"Origin": "https://otro.example"},
    )
    assert cross_origin.status_code == 403

    state = await start(api_client, "register")
    invalid = await api_client.get(CALLBACK, params={"state": "incorrecto", "code": "unused"})
    assert invalid.headers["location"] == f"{ORIGIN}/iniciar-sesion?google=invalid"
    cancelled = await api_client.get(CALLBACK, params={"state": state, "error": "access_denied"})
    assert cancelled.headers["location"] == f"{ORIGIN}/registro?google=cancelled"
    assert (await api_client.get("/api/v1/auth/me")).status_code == 401


async def test_google_sign_in_routes_existing_reviewer_to_payment_review(
    api_client: AsyncClient, google_enabled: None
) -> None:
    state = await start(api_client, "register")
    await api_client.get(CALLBACK, params={"state": state, "code": "google-code"})
    account = (await api_client.get("/api/v1/auth/me")).json()
    settings = app.dependency_overrides[get_settings]().model_copy(
        update={"payment_reviewer_ids": frozenset({UUID(account["id"])})}
    )
    app.dependency_overrides[get_settings] = lambda: settings

    csrf = api_client.cookies.get(CSRF_COOKIE)
    assert csrf is not None
    headers = {"Origin": ORIGIN, CSRF_HEADER: csrf}
    assert (
        await api_client.post("/api/v1/auth/google/start", json={"action": "link"}, headers=headers)
    ).status_code == 403
    assert (await api_client.post("/api/v1/auth/logout", headers=headers)).status_code == 204
    state = await start(api_client, "login")
    signed_in = await api_client.get(CALLBACK, params={"state": state, "code": "google-code"})
    assert signed_in.headers["location"] == f"{ORIGIN}/revision/pagos"
