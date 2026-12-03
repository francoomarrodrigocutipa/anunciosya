from datetime import UTC, datetime, timedelta

from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.auth.dependencies import CSRF_COOKIE, CSRF_HEADER, SESSION_COOKIE
from app.auth.models import Session
from app.auth.security import hash_session_token
from tests.conftest import FixtureAccount


async def login(client: AsyncClient, account: FixtureAccount) -> None:
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": account.email, "password": account.password},
    )
    assert response.status_code == 200


async def test_admin_access_matrix(
    api_client: AsyncClient,
    administrator_account: FixtureAccount,
    advertiser_account: FixtureAccount,
) -> None:
    anonymous = await api_client.get("/api/v1/admin/ads")
    assert anonymous.status_code == 401

    await login(api_client, advertiser_account)
    advertiser = await api_client.get("/api/v1/admin/ads")
    assert advertiser.status_code == 403

    api_client.cookies.clear()
    await login(api_client, administrator_account)
    admin = await api_client.get("/api/v1/admin/ads")
    assert admin.status_code == 200

    invalid_csrf = await api_client.post(
        "/api/v1/admin/ads/85b4b4a3-486e-4ed0-aad2-e70a241d5706/retire",
        json={"reason": "Motivo administrativo válido."},
        headers={CSRF_HEADER: "token-incorrecto"},
    )
    assert invalid_csrf.status_code == 403


async def test_expired_and_revoked_sessions_are_rejected(
    api_client: AsyncClient,
    administrator_account: FixtureAccount,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    await login(api_client, administrator_account)
    raw_token = api_client.cookies.get(SESSION_COOKIE)
    assert raw_token is not None

    async with test_session_factory() as session, session.begin():
        persisted = await session.scalar(
            select(Session).where(Session.token_hash == hash_session_token(raw_token))
        )
        assert persisted is not None
        persisted.expires_at = datetime.now(UTC) - timedelta(seconds=1)

    expired = await api_client.get("/api/v1/admin/ads")
    assert expired.status_code == 401

    api_client.cookies.clear()
    await login(api_client, administrator_account)
    raw_token = api_client.cookies.get(SESSION_COOKIE)
    assert raw_token is not None
    async with test_session_factory() as session, session.begin():
        persisted = await session.scalar(
            select(Session).where(Session.token_hash == hash_session_token(raw_token))
        )
        assert persisted is not None
        persisted.revoked_at = datetime.now(UTC)

    revoked = await api_client.get("/api/v1/admin/ads")
    assert revoked.status_code == 401


async def test_admin_retirement_accepts_matching_csrf_before_resource_lookup(
    api_client: AsyncClient,
    administrator_account: FixtureAccount,
) -> None:
    await login(api_client, administrator_account)
    csrf_token = api_client.cookies.get(CSRF_COOKIE)
    assert csrf_token is not None

    response = await api_client.post(
        "/api/v1/admin/ads/85b4b4a3-486e-4ed0-aad2-e70a241d5706/retire",
        json={"reason": "Motivo administrativo válido."},
        headers={CSRF_HEADER: csrf_token},
    )
    assert response.status_code == 404
