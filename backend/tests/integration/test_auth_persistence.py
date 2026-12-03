from datetime import UTC, datetime, timedelta

from httpx import AsyncClient
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.auth.dependencies import SESSION_COOKIE
from app.auth.models import Advertiser, Session
from app.auth.security import hash_session_token

ACCOUNT = {
    "email": "persistencia@example.com",
    "password": "ClaveSegura123",
}


async def test_registration_persists_only_password_hash(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    response = await api_client.post("/api/v1/auth/register", json=ACCOUNT)

    async with test_session_factory() as session:
        advertiser = await session.scalar(
            select(Advertiser).where(Advertiser.email == ACCOUNT["email"])
        )

    assert response.status_code == 201
    assert advertiser is not None
    assert advertiser.password_hash != ACCOUNT["password"]
    assert ACCOUNT["password"] not in advertiser.password_hash


async def test_expired_session_cannot_authenticate(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    await api_client.post("/api/v1/auth/register", json=ACCOUNT)
    await api_client.post("/api/v1/auth/login", json=ACCOUNT)
    raw_token = api_client.cookies.get(SESSION_COOKIE)

    async with test_session_factory() as session, session.begin():
        await session.execute(
            update(Session)
            .where(Session.token_hash == hash_session_token(raw_token))
            .values(expires_at=datetime.now(UTC) - timedelta(minutes=1))
        )

    response = await api_client.get("/api/v1/auth/me")

    assert response.status_code == 401
