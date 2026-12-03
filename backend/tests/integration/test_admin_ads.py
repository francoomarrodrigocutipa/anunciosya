import asyncio
from collections.abc import Mapping
from datetime import UTC, datetime

from httpx import ASGITransport, AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.ads.models import Ad, AdStatus
from app.auth.dependencies import CSRF_COOKIE, CSRF_HEADER
from app.auth.models import AccountRole, Advertiser
from app.auth.security import hash_password
from app.main import app
from tests.conftest import SampleRecords

ADMIN = {"email": "admin@example.com", "password": "ClaveAdmin123"}
OWNER_PASSWORD = "ClaveOwner123"


def csrf_headers(client: AsyncClient) -> dict[str, str]:
    token = client.cookies.get(CSRF_COOKIE)
    assert token is not None
    return {CSRF_HEADER: token}


async def register_login(client: AsyncClient, account: Mapping[str, str]) -> None:
    registered = await client.post("/api/v1/auth/register", json=account)
    assert registered.status_code == 201
    logged_in = await client.post("/api/v1/auth/login", json=account)
    assert logged_in.status_code == 200


async def authenticate_admin(
    client: AsyncClient,
    sessions: async_sessionmaker[AsyncSession],
) -> str:
    registered = await client.post("/api/v1/auth/register", json=ADMIN)
    assert registered.status_code == 201
    assert registered.json()["role"] == "ADVERTISER"
    async with sessions() as session, session.begin():
        admin = await session.scalar(
            select(Advertiser).where(Advertiser.email == ADMIN["email"])
        )
        assert admin is not None
        admin.role = AccountRole.ADMIN
        admin_id = str(admin.id)
    logged_in = await client.post("/api/v1/auth/login", json=ADMIN)
    assert logged_in.status_code == 200
    assert logged_in.json()["role"] == "ADMIN"
    return admin_id


async def set_owner_password(
    advertiser_id,
    sessions: async_sessionmaker[AsyncSession],
) -> str:
    async with sessions() as session, session.begin():
        owner = await session.get(Advertiser, advertiser_id)
        assert owner is not None
        owner.password_hash = hash_password(OWNER_PASSWORD)
        return owner.email


async def test_admin_routes_enforce_session_role_and_registration_cannot_escalate(
    api_client: AsyncClient,
) -> None:
    anonymous = await api_client.get("/api/v1/admin/ads")
    assert anonymous.status_code == 401

    injected = await api_client.post(
        "/api/v1/auth/register",
        json={**ADMIN, "role": "ADMIN"},
    )
    assert injected.status_code == 422

    await register_login(
        api_client,
        {"email": "advertiser@example.com", "password": "ClaveSegura123"},
    )
    forbidden = await api_client.get("/api/v1/admin/ads")
    assert forbidden.status_code == 403


async def test_admin_can_search_filter_and_retire_without_deleting_history(
    api_client: AsyncClient,
    sample_records: SampleRecords,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    admin_id = await authenticate_admin(api_client, test_session_factory)

    listed = await api_client.get("/api/v1/admin/ads")
    assert listed.status_code == 200
    assert listed.json()["total_items"] == 4
    assert "password_hash" not in listed.text
    assert "token_hash" not in listed.text

    paged = await api_client.get(
        "/api/v1/admin/ads",
        params={"page": 2, "page_size": 1},
    )
    assert paged.status_code == 200
    assert paged.json()["page"] == 2
    assert paged.json()["page_size"] == 1
    assert paged.json()["total_pages"] == 4
    assert len(paged.json()["items"]) == 1

    filtered = await api_client.get(
        "/api/v1/admin/ads",
        params={
            "q": "demo",
            "source": "DEMO",
            "status": "PUBLIC",
            "category": "SERVICIOS",
            "department_id": str(sample_records.department_id),
            "province_id": str(sample_records.province_id),
        },
    )
    assert filtered.status_code == 200
    assert [item["id"] for item in filtered.json()["items"]] == [
        str(sample_records.public_demo_id)
    ]

    invalid_location = await api_client.get(
        "/api/v1/admin/ads",
        params={"province_id": str(sample_records.province_id)},
    )
    assert invalid_location.status_code == 422

    detail = await api_client.get(
        f"/api/v1/admin/ads/{sample_records.draft_b_id}"
    )
    assert detail.status_code == 200
    assert detail.json()["id"] == str(sample_records.draft_b_id)
    assert "password_hash" not in detail.text

    retired = await api_client.post(
        f"/api/v1/admin/ads/{sample_records.public_a_id}/retire",
        json={"reason": "Contenido fraudulento confirmado."},
        headers=csrf_headers(api_client),
    )
    assert retired.status_code == 200
    body = retired.json()
    assert body["status"] == "RETIRED"
    assert body["retirement"]["reason"] == "Contenido fraudulento confirmado."
    assert body["retirement"]["administrator_id"] == admin_id

    public_detail = await api_client.get(
        f"/api/v1/ads/{sample_records.public_a_id}"
    )
    assert public_detail.status_code == 404
    public_list = await api_client.get("/api/v1/ads")
    assert public_list.status_code == 200
    assert str(sample_records.public_a_id) not in {
        item["id"] for item in public_list.json()["items"]
    }

    repeated = await api_client.post(
        f"/api/v1/admin/ads/{sample_records.public_a_id}/retire",
        json={"reason": "No debe reemplazar la decisión."},
        headers=csrf_headers(api_client),
    )
    assert repeated.status_code == 409

    async with test_session_factory() as session:
        persisted = await session.get(Ad, sample_records.public_a_id)
    assert persisted is not None
    assert persisted.status == AdStatus.RETIRED
    assert persisted.removal_reason == "Contenido fraudulento confirmado."
    assert persisted.retired_at is not None
    assert persisted.published_at is None


async def test_owner_sees_retirement_reason_and_other_advertiser_does_not(
    api_client: AsyncClient,
    sample_records: SampleRecords,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    owner_email = await set_owner_password(
        sample_records.advertiser_a_id,
        test_session_factory,
    )
    other_email = await set_owner_password(
        sample_records.advertiser_b_id,
        test_session_factory,
    )
    await authenticate_admin(api_client, test_session_factory)
    retired = await api_client.post(
        f"/api/v1/admin/ads/{sample_records.public_a_id}/retire",
        json={"reason": "El contenido incumple las normas de seguridad."},
        headers=csrf_headers(api_client),
    )
    assert retired.status_code == 200

    api_client.cookies.clear()
    owner_login = await api_client.post(
        "/api/v1/auth/login",
        json={"email": owner_email, "password": OWNER_PASSWORD},
    )
    assert owner_login.status_code == 200
    owner_detail = await api_client.get(
        f"/api/v1/advertiser/ads/{sample_records.public_a_id}"
    )
    assert owner_detail.status_code == 200
    assert owner_detail.json()["status"] == "RETIRED"
    assert owner_detail.json()["removal_reason"] == (
        "El contenido incumple las normas de seguridad."
    )

    api_client.cookies.clear()
    other_login = await api_client.post(
        "/api/v1/auth/login",
        json={"email": other_email, "password": OWNER_PASSWORD},
    )
    assert other_login.status_code == 200
    other_detail = await api_client.get(
        f"/api/v1/advertiser/ads/{sample_records.public_a_id}"
    )
    assert other_detail.status_code == 404


async def test_admin_distinguishes_voluntary_from_administrative_retirement(
    api_client: AsyncClient,
    sample_records: SampleRecords,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    withdrawn_at = datetime.now(UTC)
    async with test_session_factory() as session, session.begin():
        ad = await session.get(Ad, sample_records.public_a_id)
        assert ad is not None
        ad.status = AdStatus.WITHDRAWN
        ad.withdrawn_at = withdrawn_at

    await authenticate_admin(api_client, test_session_factory)
    detail = await api_client.get(
        f"/api/v1/admin/ads/{sample_records.public_a_id}"
    )
    administrative_retire = await api_client.post(
        f"/api/v1/admin/ads/{sample_records.public_a_id}/retire",
        json={"reason": "No debe convertir un retiro voluntario."},
        headers=csrf_headers(api_client),
    )

    assert detail.status_code == 200
    assert detail.json()["status"] == "WITHDRAWN"
    assert detail.json()["withdrawn_at"] == withdrawn_at.isoformat().replace(
        "+00:00", "Z"
    )
    assert detail.json()["retirement"] is None
    assert administrative_retire.status_code == 409

    async with test_session_factory() as session:
        persisted = await session.get(Ad, sample_records.public_a_id)
    assert persisted is not None
    assert persisted.status == AdStatus.WITHDRAWN
    assert persisted.withdrawn_at == withdrawn_at
    assert persisted.removal_reason is None
    assert persisted.retired_by_administrator_id is None


async def test_retire_requires_valid_csrf_and_reason(
    api_client: AsyncClient,
    sample_records: SampleRecords,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    await authenticate_admin(api_client, test_session_factory)
    path = f"/api/v1/admin/ads/{sample_records.draft_a_id}/retire"

    missing_csrf = await api_client.post(path, json={"reason": "Motivo válido"})
    assert missing_csrf.status_code == 403
    empty_reason = await api_client.post(
        path,
        json={"reason": "   "},
        headers=csrf_headers(api_client),
    )
    assert empty_reason.status_code == 422
    injected_actor = await api_client.post(
        path,
        json={
            "reason": "Motivo válido",
            "retired_by_administrator_id": str(sample_records.advertiser_a_id),
        },
        headers=csrf_headers(api_client),
    )
    assert injected_actor.status_code == 422

    retired_draft = await api_client.post(
        path,
        json={"reason": "Borrador retirado por incumplimiento."},
        headers=csrf_headers(api_client),
    )
    assert retired_draft.status_code == 200
    assert retired_draft.json()["status"] == "RETIRED"

    async with test_session_factory() as session:
        persisted = await session.get(Ad, sample_records.draft_a_id)
    assert persisted is not None
    assert persisted.status == AdStatus.RETIRED
    assert persisted.removal_reason == "Borrador retirado por incumplimiento."


async def test_two_concurrent_retirements_preserve_the_first_decision(
    api_client: AsyncClient,
    sample_records: SampleRecords,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    await authenticate_admin(api_client, test_session_factory)
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as second_client:
        second_login = await second_client.post("/api/v1/auth/login", json=ADMIN)
        assert second_login.status_code == 200

        first_request = api_client.post(
            f"/api/v1/admin/ads/{sample_records.public_demo_id}/retire",
            json={"reason": "Primera decisión administrativa."},
            headers=csrf_headers(api_client),
        )
        second_request = second_client.post(
            f"/api/v1/admin/ads/{sample_records.public_demo_id}/retire",
            json={"reason": "Segunda decisión que no debe reemplazar la primera."},
            headers=csrf_headers(second_client),
        )
        responses = await asyncio.gather(first_request, second_request)

    assert sorted(response.status_code for response in responses) == [200, 409]
    winner = next(response for response in responses if response.status_code == 200)
    async with test_session_factory() as session:
        persisted = await session.get(Ad, sample_records.public_demo_id)
    assert persisted is not None
    assert persisted.removal_reason == winner.json()["retirement"]["reason"]
