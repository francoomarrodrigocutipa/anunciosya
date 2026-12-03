import uuid
from typing import Any

from alembic import command
from alembic.config import Config
from httpx import ASGITransport, AsyncClient
from sqlalchemy import func, inspect, select, text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from app.ads.models import Ad, AdCategory, AdSource, AdStatus
from app.auth.dependencies import CSRF_COOKIE, CSRF_HEADER
from app.auth.models import Advertiser, Session
from app.auth.repository import AdvertiserRepository
from app.locations.models import Department, Province
from app.main import app

ACCOUNT_A = {"email": "perfil-a@example.com", "password": "ClaveSegura123"}
ACCOUNT_B = {"email": "perfil-b@example.com", "password": "ClaveSegura123"}


async def authenticate(client: AsyncClient, account: dict[str, str]) -> None:
    assert (await client.post("/api/v1/auth/register", json=account)).status_code == 201
    assert (await client.post("/api/v1/auth/login", json=account)).status_code == 200


def csrf_headers(client: AsyncClient) -> dict[str, str]:
    token = client.cookies.get(CSRF_COOKIE)
    assert token is not None
    return {CSRF_HEADER: token}


def update_payload(current: dict[str, Any]) -> dict[str, Any]:
    return {
        "profile_name": "Servicios Regionales",
        "profile_phone": "+51 988 123 456",
        "profile_contact_email": "PERFIL@EXAMPLE.COM",
        "expected_updated_at": current["updated_at"],
    }


async def test_profile_migration_is_nullable_and_preserves_legacy_account(
    clean_database: None,
    test_engine: AsyncEngine,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    async with test_engine.connect() as connection:
        columns = await connection.run_sync(
            lambda sync: {
                item["name"]: item
                for item in inspect(sync).get_columns("advertisers")
            }
        )
    assert columns["profile_name"]["nullable"] is True
    assert columns["profile_phone"]["nullable"] is True
    assert columns["profile_contact_email"]["nullable"] is True

    legacy = Advertiser(
        email="legacy-profile@example.com",
        password_hash="legacy-hash",
    )
    async with test_session_factory() as session, session.begin():
        session.add(legacy)
    async with test_session_factory() as session:
        persisted = await session.get(Advertiser, legacy.id)
    assert persisted is not None
    assert persisted.email == "legacy-profile@example.com"
    assert persisted.password_hash == "legacy-hash"
    assert persisted.profile_name is None
    assert persisted.profile_phone is None
    assert persisted.profile_contact_email is None


async def test_profile_migration_upgrades_an_account_created_on_0005(
    clean_database: None,
    migrated_database: str,
    test_engine: AsyncEngine,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    alembic_config = Config("alembic.ini")
    alembic_config.set_main_option(
        "sqlalchemy.url",
        migrated_database.replace("%", "%%"),
    )
    legacy_id = uuid.UUID("275e4db4-27af-4942-ad6c-98cb779cd093")

    await test_engine.dispose()
    command.downgrade(alembic_config, "0005")
    try:
        async with test_engine.begin() as connection:
            await connection.execute(
                text(
                    "INSERT INTO advertisers (id, email, password_hash) "
                    "VALUES (:id, :email, :password_hash)"
                ),
                {
                    "id": legacy_id,
                    "email": "upgrade-legacy@example.com",
                    "password_hash": "legacy-password-hash",
                },
            )
        await test_engine.dispose()
        command.upgrade(alembic_config, "head")

        async with test_session_factory() as session:
            advertiser = await session.get(Advertiser, legacy_id)
        assert advertiser is not None
        assert advertiser.email == "upgrade-legacy@example.com"
        assert advertiser.password_hash == "legacy-password-hash"
        assert advertiser.profile_name is None
        assert advertiser.profile_phone is None
        assert advertiser.profile_contact_email is None
    finally:
        await test_engine.dispose()
        command.upgrade(alembic_config, "head")


async def test_profile_update_changes_only_authenticated_account_profile(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    await authenticate(api_client, ACCOUNT_A)
    current = (await api_client.get("/api/v1/advertiser/profile")).json()

    department = Department(code="PROFILE", name="Departamento perfil")
    async with test_session_factory() as session, session.begin():
        advertiser = await session.scalar(
            select(Advertiser).where(Advertiser.email == ACCOUNT_A["email"])
        )
        assert advertiser is not None
        original_hash = advertiser.password_hash
        session_count = await session.scalar(select(func.count()).select_from(Session))
        session.add(department)
        await session.flush()
        province = Province(
            department_id=department.id,
            code="PROFILE-P",
            name="Provincia perfil",
        )
        session.add(province)
        await session.flush()
        ad = Ad(
            owner_advertiser_id=advertiser.id,
            source=AdSource.ADVERTISER,
            status=AdStatus.PUBLIC,
            category=AdCategory.SERVICIOS,
            title="Anuncio con contacto independiente",
            description="Descripción válida que mantiene su contacto después del perfil.",
            department_id=department.id,
            province_id=province.id,
            contact_name="Contacto del anuncio",
            contact_phone="+51900111222",
            contact_email="ad-contact@example.com",
        )
        session.add(ad)
        await session.flush()
        advertiser_id = advertiser.id
        ad_id = ad.id

    response = await api_client.put(
        "/api/v1/advertiser/profile",
        json=update_payload(current),
        headers=csrf_headers(api_client),
    )
    assert response.status_code == 200

    async with test_session_factory() as session:
        persisted = await session.get(Advertiser, advertiser_id)
        persisted_ad = await session.get(Ad, ad_id)
        persisted_sessions = await session.scalar(
            select(func.count()).select_from(Session)
        )
    assert persisted is not None
    assert persisted.profile_name == "Servicios Regionales"
    assert persisted.profile_phone == "+51988123456"
    assert persisted.profile_contact_email == "perfil@example.com"
    assert persisted.email == ACCOUNT_A["email"]
    assert persisted.password_hash == original_hash
    assert persisted_sessions == session_count
    assert persisted_ad is not None
    assert persisted_ad.contact_name == "Contacto del anuncio"
    assert persisted_ad.contact_phone == "+51900111222"
    assert persisted_ad.contact_email == "ad-contact@example.com"


async def test_profile_isolated_between_advertisers(
    api_client: AsyncClient,
) -> None:
    await authenticate(api_client, ACCOUNT_A)
    profile_a = (await api_client.get("/api/v1/advertiser/profile")).json()
    updated_a = await api_client.put(
        "/api/v1/advertiser/profile",
        json=update_payload(profile_a),
        headers=csrf_headers(api_client),
    )
    assert updated_a.status_code == 200
    advertiser_a_id = updated_a.json()["id"]

    api_client.cookies.clear()
    await authenticate(api_client, ACCOUNT_B)
    profile_b = await api_client.get("/api/v1/advertiser/profile")

    assert profile_b.status_code == 200
    assert profile_b.json()["id"] != advertiser_a_id
    assert profile_b.json()["profile_name"] is None
    assert (
        await api_client.get(f"/api/v1/advertiser/profile/{advertiser_a_id}")
    ).status_code == 404


async def test_profile_rejects_invalid_protected_and_stale_updates(
    api_client: AsyncClient,
) -> None:
    await authenticate(api_client, ACCOUNT_A)
    current = (await api_client.get("/api/v1/advertiser/profile")).json()

    invalid = await api_client.put(
        "/api/v1/advertiser/profile",
        json={
            **update_payload(current),
            "profile_name": " ",
            "profile_phone": "",
            "profile_contact_email": "",
        },
        headers=csrf_headers(api_client),
    )
    invalid_csrf = await api_client.put(
        "/api/v1/advertiser/profile",
        json=update_payload(current),
        headers={CSRF_HEADER: "invalid-csrf-token"},
    )
    protected = await api_client.put(
        "/api/v1/advertiser/profile",
        json={**update_payload(current), "email": "attacker@example.com"},
        headers=csrf_headers(api_client),
    )
    first = await api_client.put(
        "/api/v1/advertiser/profile",
        json=update_payload(current),
        headers=csrf_headers(api_client),
    )
    stale = await api_client.put(
        "/api/v1/advertiser/profile",
        json={**update_payload(current), "profile_name": "Versión obsoleta"},
        headers=csrf_headers(api_client),
    )

    assert invalid.status_code == 422
    assert "profile_name" in invalid.json()["error"]["fields"]
    assert "profile_contact_email" in invalid.json()["error"]["fields"]
    assert invalid_csrf.status_code == 403
    assert protected.status_code == 422
    assert first.status_code == 200
    assert stale.status_code == 409
    assert stale.json()["error"]["code"] == "profile_conflict"
    persisted = await api_client.get("/api/v1/advertiser/profile")
    assert persisted.json()["profile_name"] == "Servicios Regionales"


async def test_profile_update_failure_rolls_back(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
    monkeypatch: Any,
) -> None:
    await authenticate(api_client, ACCOUNT_A)
    current = (await api_client.get("/api/v1/advertiser/profile")).json()

    async def fail_flush(_repository: AdvertiserRepository) -> None:
        raise RuntimeError("simulated profile failure")

    monkeypatch.setattr(AdvertiserRepository, "flush", fail_flush)
    async with AsyncClient(
        transport=ASGITransport(app=app, raise_app_exceptions=False),
        base_url="http://test",
        cookies=api_client.cookies,
    ) as failure_client:
        response = await failure_client.put(
            "/api/v1/advertiser/profile",
            json=update_payload(current),
            headers=csrf_headers(api_client),
        )

    assert response.status_code == 500
    assert response.json()["error"]["code"] == "internal_error"
    async with test_session_factory() as session:
        persisted = await session.scalar(
            select(Advertiser).where(Advertiser.email == ACCOUNT_A["email"])
        )
    assert persisted is not None
    assert persisted.profile_name is None
    assert persisted.profile_phone is None
    assert persisted.profile_contact_email is None
