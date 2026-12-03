from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.auth.dependencies import CSRF_COOKIE, CSRF_HEADER, SESSION_COOKIE
from app.auth.models import Session
from app.auth.security import hash_session_token

VALID_ACCOUNT = {
    "email": "anunciante@example.com",
    "password": "ClaveSegura123",
}


async def test_registration_does_not_start_session(api_client: AsyncClient) -> None:
    response = await api_client.post("/api/v1/auth/register", json=VALID_ACCOUNT)

    assert response.status_code == 201
    assert response.json()["email"] == VALID_ACCOUNT["email"]
    assert "password" not in response.text
    assert SESSION_COOKIE not in api_client.cookies


async def test_duplicate_registration_is_rejected(api_client: AsyncClient) -> None:
    first = await api_client.post("/api/v1/auth/register", json=VALID_ACCOUNT)
    second = await api_client.post("/api/v1/auth/register", json=VALID_ACCOUNT)

    assert first.status_code == 201
    assert second.status_code == 409
    assert second.json()["error"]["message"] == "Ya existe una cuenta con ese correo."


async def test_invalid_registration_reports_password_field(api_client: AsyncClient) -> None:
    response = await api_client.post(
        "/api/v1/auth/register",
        json={"email": "anunciante@example.com", "password": "debil"},
    )

    assert response.status_code == 422
    assert "password" in response.json()["error"]["fields"]


async def test_invalid_login_does_not_enumerate_accounts(api_client: AsyncClient) -> None:
    await api_client.post("/api/v1/auth/register", json=VALID_ACCOUNT)
    wrong_password = await api_client.post(
        "/api/v1/auth/login",
        json={**VALID_ACCOUNT, "password": "ClaveErronea123"},
    )
    missing_account = await api_client.post(
        "/api/v1/auth/login",
        json={"email": "no-existe@example.com", "password": "ClaveErronea123"},
    )

    assert wrong_password.status_code == 401
    assert missing_account.status_code == 401
    assert wrong_password.json() == missing_account.json()


async def test_login_me_and_logout_revoke_server_session(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    await api_client.post("/api/v1/auth/register", json=VALID_ACCOUNT)
    login = await api_client.post("/api/v1/auth/login", json=VALID_ACCOUNT)

    assert login.status_code == 200
    assert SESSION_COOKIE in api_client.cookies
    assert CSRF_COOKIE in api_client.cookies
    session_cookie_header = next(
        header
        for header in login.headers.get_list("set-cookie")
        if header.startswith(f"{SESSION_COOKIE}=")
    )
    assert "HttpOnly" in session_cookie_header
    assert "SameSite=lax" in session_cookie_header

    me = await api_client.get("/api/v1/auth/me")
    assert me.status_code == 200
    assert me.json()["email"] == VALID_ACCOUNT["email"]

    missing_csrf = await api_client.post("/api/v1/auth/logout")
    assert missing_csrf.status_code == 403

    csrf_token = api_client.cookies.get(CSRF_COOKIE)
    raw_session_token = api_client.cookies.get(SESSION_COOKIE)
    assert csrf_token is not None
    assert raw_session_token is not None
    logout = await api_client.post(
        "/api/v1/auth/logout",
        headers={CSRF_HEADER: csrf_token},
    )
    assert logout.status_code == 204

    async with test_session_factory() as session:
        persisted_session = await session.scalar(
            select(Session).where(
                Session.token_hash == hash_session_token(raw_session_token)
            )
        )
    assert persisted_session is not None
    assert persisted_session.revoked_at is not None

    api_client.cookies.set(SESSION_COOKIE, raw_session_token)
    after_logout = await api_client.get("/api/v1/auth/me")
    assert after_logout.status_code == 401


async def test_anonymous_me_is_rejected(api_client: AsyncClient) -> None:
    response = await api_client.get("/api/v1/auth/me")

    assert response.status_code == 401
    assert response.json()["error"]["message"] == "Autenticación requerida."
