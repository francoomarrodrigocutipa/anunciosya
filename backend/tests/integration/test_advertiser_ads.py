import asyncio
from collections.abc import Mapping
from datetime import UTC, datetime, timedelta
from typing import Any

from httpx import ASGITransport, AsyncClient
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.ads.models import (
    Ad,
    AdCategory,
    AdSource,
    AdStatus,
    PaymentStatus,
    SimulatedPayment,
)
from app.ads.repository import AdRepository
from app.auth.dependencies import CSRF_COOKIE, CSRF_HEADER
from app.auth.models import AccountRole, Advertiser
from app.locations.models import Department, Province
from app.main import app

ACCOUNT_A = {"email": "owner-a@example.com", "password": "ClaveSegura123"}
ACCOUNT_B = {"email": "owner-b@example.com", "password": "ClaveSegura123"}


async def authenticate(client: AsyncClient, account: Mapping[str, str]) -> None:
    register = await client.post("/api/v1/auth/register", json=account)
    assert register.status_code == 201
    login = await client.post("/api/v1/auth/login", json=account)
    assert login.status_code == 200


def csrf_headers(client: AsyncClient) -> dict[str, str]:
    token = client.cookies.get(CSRF_COOKIE)
    assert token is not None
    return {CSRF_HEADER: token}


async def add_locations(
    test_session_factory: async_sessionmaker[AsyncSession],
) -> tuple[Department, Province, Province]:
    first_department = Department(code="HU02-A", name="Departamento A")
    second_department = Department(code="HU02-B", name="Departamento B")
    async with test_session_factory() as session, session.begin():
        session.add_all([first_department, second_department])
        await session.flush()
        first_province = Province(
            department_id=first_department.id,
            code="HU02-A-P",
            name="Provincia A",
        )
        second_province = Province(
            department_id=second_department.id,
            code="HU02-B-P",
            name="Provincia B",
        )
        session.add_all([first_province, second_province])
        await session.flush()
    return first_department, first_province, second_province


def ad_payload(department: Department, province: Province) -> dict[str, Any]:
    return {
        "title": "Servicio técnico regional",
        "description": "Brindamos asistencia técnica profesional en toda la provincia.",
        "category": "SERVICIOS",
        "department_id": str(department.id),
        "province_id": str(province.id),
        "contact_name": "Equipo técnico",
        "contact_phone": "+51 999-123-456",
        "contact_email": "",
    }


async def create_owned_draft(
    client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
    department: Department,
    province: Province,
) -> dict[str, Any]:
    created = await client.post(
        "/api/v1/advertiser/ads",
        json=ad_payload(department, province),
        headers=csrf_headers(client),
    )
    assert created.status_code == 201
    ad_id = created.json()["id"]
    detail = await client.get(f"/api/v1/advertiser/ads/{ad_id}")
    assert detail.status_code == 200
    return detail.json()


def update_payload(
    ad: Mapping[str, Any],
    department: Department,
    province: Province,
) -> dict[str, Any]:
    return {
        "title": "Servicio técnico regional actualizado",
        "description": "Descripción actualizada con información suficiente para el anuncio.",
        "category": "COMERCIAL",
        "department_id": str(department.id),
        "province_id": str(province.id),
        "contact_name": "Equipo comercial",
        "contact_phone": "+51 (988) 123-456",
        "contact_email": "",
        "expected_updated_at": ad["updated_at"],
    }


async def test_retired_ad_remains_visible_only_to_owner_with_reason(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    created = await create_owned_draft(
        api_client,
        test_session_factory,
        department,
        province,
    )

    async with test_session_factory() as session, session.begin():
        administrator = Advertiser(
            email="retirement-admin@example.com",
            password_hash="controlled-test-hash",
            role=AccountRole.ADMIN,
        )
        session.add(administrator)
        await session.flush()
        ad = await session.get(Ad, created["id"])
        assert ad is not None
        ad.status = AdStatus.RETIRED
        ad.removal_reason = "El anuncio incumple las normas."
        ad.retired_at = datetime.now(UTC)
        ad.retired_by_administrator_id = administrator.id

    owner_detail = await api_client.get(f"/api/v1/advertiser/ads/{created['id']}")
    assert owner_detail.status_code == 200
    assert owner_detail.json()["status"] == "RETIRED"
    assert owner_detail.json()["removal_reason"] == "El anuncio incumple las normas."

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as other_client:
        await authenticate(other_client, ACCOUNT_B)
        other_detail = await other_client.get(
            f"/api/v1/advertiser/ads/{created['id']}"
        )
    assert other_detail.status_code == 404


async def test_create_saves_owned_draft_and_normalizes_data(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)

    response = await api_client.post(
        "/api/v1/advertiser/ads",
        json=ad_payload(department, province),
        headers=csrf_headers(api_client),
    )

    assert response.status_code == 201
    body = response.json()
    assert body["source"] == "ADVERTISER"
    assert body["status"] == "DRAFT"
    assert body["published_at"] is None
    assert body["department"]["name"] == department.name
    assert body["province"]["name"] == province.name
    assert body["contact_phone"] == "+51999123456"

    async with test_session_factory() as session:
        persisted = await session.get(Ad, body["id"])
    assert persisted is not None
    async with test_session_factory() as session:
        owner_id = await session.scalar(
            select(Advertiser.id).where(Advertiser.email == ACCOUNT_A["email"])
        )
    assert persisted.owner_advertiser_id == owner_id
    assert persisted.source == AdSource.ADVERTISER
    assert persisted.status == AdStatus.DRAFT
    assert persisted.published_at is None

    public_detail = await api_client.get(f"/api/v1/ads/{body['id']}")
    public_search = await api_client.get(
        "/api/v1/ads",
        params={
            "department_id": department.id,
            "province_id": province.id,
            "category": "SERVICIOS",
        },
    )
    assert public_detail.status_code == 404
    assert public_search.status_code == 200
    assert public_search.json()["items"] == []


async def test_invalid_location_reports_field_and_does_not_persist(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    department, _, province_from_other_department = await add_locations(
        test_session_factory
    )
    await authenticate(api_client, ACCOUNT_A)

    response = await api_client.post(
        "/api/v1/advertiser/ads",
        json=ad_payload(department, province_from_other_department),
        headers=csrf_headers(api_client),
    )

    assert response.status_code == 422
    assert "province_id" in response.json()["error"]["fields"]
    async with test_session_factory() as session:
        count = await session.scalar(select(func.count()).select_from(Ad))
    assert count == 0


async def test_creation_rejects_client_controlled_owner_or_status(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    payload = ad_payload(department, province)
    payload["status"] = "PUBLIC"
    payload["owner_advertiser_id"] = "00000000-0000-0000-0000-000000000001"

    response = await api_client.post(
        "/api/v1/advertiser/ads",
        json=payload,
        headers=csrf_headers(api_client),
    )

    assert response.status_code == 422
    async with test_session_factory() as session:
        count = await session.scalar(select(func.count()).select_from(Ad))
    assert count == 0


async def test_save_failure_returns_no_false_success_and_rolls_back(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
    monkeypatch: Any,
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)

    async def fail_add(_repository: AdRepository, _ad: Ad) -> Ad:
        raise RuntimeError("simulated database failure")

    monkeypatch.setattr(AdRepository, "add", fail_add)
    async with AsyncClient(
        transport=ASGITransport(app=app, raise_app_exceptions=False),
        base_url="http://test",
        cookies=api_client.cookies,
    ) as failure_client:
        response = await failure_client.post(
            "/api/v1/advertiser/ads",
            json=ad_payload(department, province),
            headers=csrf_headers(api_client),
        )

    assert response.status_code == 500
    assert response.json()["error"]["code"] == "internal_error"
    async with test_session_factory() as session:
        count = await session.scalar(select(func.count()).select_from(Ad))
    assert count == 0


async def test_private_list_and_detail_are_isolated_by_owner(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    created = await api_client.post(
        "/api/v1/advertiser/ads",
        json=ad_payload(department, province),
        headers=csrf_headers(api_client),
    )
    ad_id = created.json()["id"]

    owner_list = await api_client.get("/api/v1/advertiser/ads")
    owner_detail = await api_client.get(f"/api/v1/advertiser/ads/{ad_id}")
    assert owner_list.status_code == 200
    assert [item["id"] for item in owner_list.json()["items"]] == [ad_id]
    assert owner_detail.status_code == 200

    api_client.cookies.clear()
    await authenticate(api_client, ACCOUNT_B)
    other_list = await api_client.get("/api/v1/advertiser/ads")
    other_detail = await api_client.get(f"/api/v1/advertiser/ads/{ad_id}")
    assert other_list.status_code == 200
    assert other_list.json()["items"] == []
    assert other_detail.status_code == 404
    assert other_detail.json()["error"]["message"] == "Anuncio no disponible."


async def test_anonymous_cannot_create_list_or_read_private_ads(
    api_client: AsyncClient,
) -> None:
    create = await api_client.post("/api/v1/advertiser/ads", json={})
    listing = await api_client.get("/api/v1/advertiser/ads")
    detail = await api_client.get(
        "/api/v1/advertiser/ads/00000000-0000-0000-0000-000000000001"
    )

    assert create.status_code == 401
    assert listing.status_code == 401
    assert detail.status_code == 401


async def test_owner_updates_draft_without_changing_immutable_fields(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    draft = await create_owned_draft(
        api_client,
        test_session_factory,
        department,
        province,
    )
    async with test_session_factory() as session:
        before = await session.get(Ad, draft["id"])
        assert before is not None
        owner_id = before.owner_advertiser_id
        created_at = before.created_at
        count_before = await session.scalar(select(func.count()).select_from(Ad))

    response = await api_client.put(
        f"/api/v1/advertiser/ads/{draft['id']}",
        json=update_payload(draft, department, province),
        headers=csrf_headers(api_client),
    )

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == draft["id"]
    assert body["status"] == "DRAFT"
    assert body["source"] == "ADVERTISER"
    assert body["title"] == "Servicio técnico regional actualizado"
    assert body["description"] == (
        "Descripción actualizada con información suficiente para el anuncio."
    )
    assert body["category"] == "COMERCIAL"
    assert body["department"]["id"] == str(department.id)
    assert body["province"]["id"] == str(province.id)
    assert body["contact_name"] == "Equipo comercial"
    assert body["contact_phone"] == "+51988123456"
    assert body["contact_email"] is None
    assert body["updated_at"] != draft["updated_at"]
    async with test_session_factory() as session:
        persisted = await session.get(Ad, draft["id"])
        count_after = await session.scalar(select(func.count()).select_from(Ad))
    assert persisted is not None
    assert persisted.owner_advertiser_id == owner_id
    assert persisted.source == AdSource.ADVERTISER
    assert persisted.status == AdStatus.DRAFT
    assert persisted.created_at == created_at
    assert count_after == count_before


async def test_update_rejects_invalid_location_without_changes(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    department, province, province_from_other_department = await add_locations(
        test_session_factory
    )
    await authenticate(api_client, ACCOUNT_A)
    draft = await create_owned_draft(
        api_client,
        test_session_factory,
        department,
        province,
    )
    payload = update_payload(draft, department, province)
    payload["province_id"] = str(province_from_other_department.id)

    response = await api_client.put(
        f"/api/v1/advertiser/ads/{draft['id']}",
        json=payload,
        headers=csrf_headers(api_client),
    )

    assert response.status_code == 422
    assert "province_id" in response.json()["error"]["fields"]
    unchanged = await api_client.get(f"/api/v1/advertiser/ads/{draft['id']}")
    assert unchanged.json()["title"] == draft["title"]

    missing_department_payload = update_payload(draft, department, province)
    missing_department_payload["department_id"] = (
        "00000000-0000-0000-0000-000000000001"
    )
    missing_department = await api_client.put(
        f"/api/v1/advertiser/ads/{draft['id']}",
        json=missing_department_payload,
        headers=csrf_headers(api_client),
    )

    assert missing_department.status_code == 422
    assert "department_id" in missing_department.json()["error"]["fields"]
    still_unchanged = await api_client.get(f"/api/v1/advertiser/ads/{draft['id']}")
    assert still_unchanged.json()["title"] == draft["title"]
    assert still_unchanged.json()["updated_at"] == draft["updated_at"]

    missing_province_payload = update_payload(draft, department, province)
    missing_province_payload["province_id"] = (
        "00000000-0000-0000-0000-000000000002"
    )
    missing_province = await api_client.put(
        f"/api/v1/advertiser/ads/{draft['id']}",
        json=missing_province_payload,
        headers=csrf_headers(api_client),
    )

    assert missing_province.status_code == 422
    assert "province_id" in missing_province.json()["error"]["fields"]
    after_missing_province = await api_client.get(
        f"/api/v1/advertiser/ads/{draft['id']}"
    )
    assert after_missing_province.json()["title"] == draft["title"]
    assert after_missing_province.json()["updated_at"] == draft["updated_at"]


async def test_update_rejects_other_owner_and_missing_id_uniformly(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    draft = await create_owned_draft(
        api_client,
        test_session_factory,
        department,
        province,
    )
    demo = Ad(
        source=AdSource.DEMO,
        status=AdStatus.PUBLIC,
        category=AdCategory(draft["category"]),
        title="Anuncio demo no editable",
        description="Descripción válida para comprobar el rechazo de edición del demo.",
        department_id=department.id,
        province_id=province.id,
        contact_name="Contacto demo",
        contact_email="demo@example.com",
    )
    async with test_session_factory() as session, session.begin():
        session.add(demo)
        await session.flush()
        demo_id = demo.id
    payload = update_payload(draft, department, province)
    api_client.cookies.clear()
    await authenticate(api_client, ACCOUNT_B)

    other_owner = await api_client.put(
        f"/api/v1/advertiser/ads/{draft['id']}",
        json=payload,
        headers=csrf_headers(api_client),
    )
    missing = await api_client.put(
        "/api/v1/advertiser/ads/00000000-0000-0000-0000-000000000001",
        json=payload,
        headers=csrf_headers(api_client),
    )
    demo_response = await api_client.put(
        f"/api/v1/advertiser/ads/{demo_id}",
        json=payload,
        headers=csrf_headers(api_client),
    )

    assert other_owner.status_code == 404
    assert missing.status_code == 404
    assert demo_response.status_code == 404
    assert other_owner.json() == missing.json()
    assert demo_response.json() == missing.json()
    assert other_owner.json()["error"]["code"] == "ad_not_available"
    async with test_session_factory() as session:
        persisted_draft = await session.get(Ad, draft["id"])
        persisted_demo = await session.get(Ad, demo_id)
    assert persisted_draft is not None
    assert persisted_draft.title == draft["title"]
    assert persisted_draft.status == AdStatus.DRAFT
    assert persisted_demo is not None
    assert persisted_demo.title == "Anuncio demo no editable"
    assert persisted_demo.status == AdStatus.PUBLIC


async def test_update_public_and_expired_ads_preserves_payment_and_expiration(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    public = await api_client.post(
        "/api/v1/advertiser/ads",
        json=ad_payload(department, province),
        headers=csrf_headers(api_client),
    )
    assert public.status_code == 201
    public_body = public.json()
    published_at = datetime.now(UTC) - timedelta(days=2)
    expires_at = published_at + timedelta(days=15)
    async with test_session_factory() as session, session.begin():
        persisted_public = await session.get(Ad, public_body["id"])
        assert persisted_public is not None
        persisted_public.status = AdStatus.PUBLIC
        persisted_public.published_at = published_at
        persisted_public.expires_at = expires_at
        persisted_public.updated_at = datetime.now(UTC)
        await session.flush()
        public_body["updated_at"] = persisted_public.updated_at.isoformat()

    public_payload = update_payload(public_body, department, province)
    public_payload["title"] = "Anuncio público editado sin nuevo pago"
    direct_public = await api_client.put(
        f"/api/v1/advertiser/ads/{public_body['id']}",
        json=public_payload,
        headers=csrf_headers(api_client),
    )

    assert direct_public.status_code == 200
    assert direct_public.json()["title"] == public_payload["title"]
    assert direct_public.json()["published_at"] == published_at.isoformat().replace(
        "+00:00", "Z"
    )
    assert direct_public.json()["expires_at"] == expires_at.isoformat().replace(
        "+00:00", "Z"
    )
    async with test_session_factory() as session:
        edited_public = await session.get(Ad, public_body["id"])
        payment_count = await session.scalar(
            select(func.count()).select_from(SimulatedPayment)
        )
    assert edited_public is not None
    assert edited_public.title == public_payload["title"]
    assert edited_public.status == AdStatus.PUBLIC
    assert edited_public.published_at == published_at
    assert edited_public.expires_at == expires_at
    assert payment_count == 0

    async with test_session_factory() as session, session.begin():
        expired = await session.get(Ad, public_body["id"])
        assert expired is not None
        expired.published_at = datetime.now(UTC) - timedelta(days=16)
        expired.expires_at = expired.published_at + timedelta(days=15)
        expired.updated_at = datetime.now(UTC)
        await session.flush()
        expired_updated_at = expired.updated_at
        expired_published_at = expired.published_at
        expired_expires_at = expired.expires_at

    expired_payload = update_payload(
        {**direct_public.json(), "updated_at": expired_updated_at.isoformat()},
        department,
        province,
    )
    expired_payload["title"] = "Anuncio vencido editado sin republicación"
    expired_response = await api_client.put(
        f"/api/v1/advertiser/ads/{public_body['id']}",
        json=expired_payload,
        headers=csrf_headers(api_client),
    )

    assert expired_response.status_code == 200
    assert expired_response.json()["expiry_status"] == "EXPIRED"
    assert expired_response.json()["status"] == "PUBLIC"
    async with test_session_factory() as session:
        edited_expired = await session.get(Ad, public_body["id"])
        payment_count = await session.scalar(
            select(func.count()).select_from(SimulatedPayment)
        )
    assert edited_expired is not None
    assert edited_expired.published_at == expired_published_at
    assert edited_expired.expires_at == expired_expires_at
    assert edited_expired.status == AdStatus.PUBLIC
    assert payment_count == 0


async def test_update_rejects_voluntary_and_administrative_withdrawals(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    draft = await create_owned_draft(
        api_client,
        test_session_factory,
        department,
        province,
    )
    payload = update_payload(draft, department, province)

    for blocked_status in (AdStatus.WITHDRAWN, AdStatus.RETIRED):
        async with test_session_factory() as session, session.begin():
            ad = await session.get(Ad, draft["id"])
            assert ad is not None
            ad.status = blocked_status
            if blocked_status == AdStatus.WITHDRAWN:
                ad.withdrawn_at = datetime.now(UTC)
            else:
                ad.withdrawn_at = None
                ad.removal_reason = "Retiro administrativo de prueba."
                ad.retired_at = datetime.now(UTC)
                ad.retired_by_administrator_id = ad.owner_advertiser_id
            ad.updated_at = datetime.now(UTC)
            await session.flush()
            payload["expected_updated_at"] = ad.updated_at.isoformat()

        response = await api_client.put(
            f"/api/v1/advertiser/ads/{draft['id']}",
            json=payload,
            headers=csrf_headers(api_client),
        )
        assert response.status_code == 409
        assert response.json()["error"]["code"] == "ad_not_editable"

        if blocked_status == AdStatus.WITHDRAWN:
            async with test_session_factory() as session, session.begin():
                ad = await session.get(Ad, draft["id"])
                assert ad is not None
                ad.status = AdStatus.DRAFT
                ad.withdrawn_at = None


async def test_update_requires_session_and_csrf(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    draft = await create_owned_draft(
        api_client,
        test_session_factory,
        department,
        province,
    )
    payload = update_payload(draft, department, province)

    without_csrf = await api_client.put(
        f"/api/v1/advertiser/ads/{draft['id']}",
        json=payload,
    )
    assert without_csrf.status_code == 403
    unchanged = await api_client.get(f"/api/v1/advertiser/ads/{draft['id']}")
    assert unchanged.json()["title"] == draft["title"]

    api_client.cookies.clear()
    without_session = await api_client.put(
        f"/api/v1/advertiser/ads/{draft['id']}",
        json=payload,
    )
    assert without_session.status_code == 401
    async with test_session_factory() as session:
        persisted = await session.get(Ad, draft["id"])
    assert persisted is not None
    assert persisted.title == draft["title"]


async def test_stale_update_does_not_overwrite_latest_version(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    draft = await create_owned_draft(
        api_client,
        test_session_factory,
        department,
        province,
    )
    first_payload = update_payload(draft, department, province)
    first_payload["title"] = "Primera actualización vigente"
    first = await api_client.put(
        f"/api/v1/advertiser/ads/{draft['id']}",
        json=first_payload,
        headers=csrf_headers(api_client),
    )
    assert first.status_code == 200

    stale_payload = update_payload(draft, department, province)
    stale_payload["title"] = "Actualización antigua rechazada"
    stale = await api_client.put(
        f"/api/v1/advertiser/ads/{draft['id']}",
        json=stale_payload,
        headers=csrf_headers(api_client),
    )

    assert stale.status_code == 409
    assert stale.json()["error"]["code"] == "edit_conflict"
    current = await api_client.get(f"/api/v1/advertiser/ads/{draft['id']}")
    assert current.json()["title"] == "Primera actualización vigente"


async def test_deleted_ad_is_not_recreated_by_update(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    draft = await create_owned_draft(
        api_client,
        test_session_factory,
        department,
        province,
    )
    async with test_session_factory() as session, session.begin():
        ad = await session.get(Ad, draft["id"])
        assert ad is not None
        await session.delete(ad)

    response = await api_client.put(
        f"/api/v1/advertiser/ads/{draft['id']}",
        json=update_payload(draft, department, province),
        headers=csrf_headers(api_client),
    )

    assert response.status_code == 404
    async with test_session_factory() as session:
        count = await session.scalar(select(func.count()).select_from(Ad))
    assert count == 0


async def test_update_failure_rolls_back_all_changes(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
    monkeypatch: Any,
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    draft = await create_owned_draft(
        api_client,
        test_session_factory,
        department,
        province,
    )

    async def fail_flush(_repository: AdRepository) -> None:
        raise RuntimeError("simulated update failure")

    monkeypatch.setattr(AdRepository, "flush", fail_flush)
    async with AsyncClient(
        transport=ASGITransport(app=app, raise_app_exceptions=False),
        base_url="http://test",
        cookies=api_client.cookies,
    ) as failure_client:
        response = await failure_client.put(
            f"/api/v1/advertiser/ads/{draft['id']}",
            json=update_payload(draft, department, province),
            headers=csrf_headers(api_client),
        )

    assert response.status_code == 500
    assert response.json()["error"]["code"] == "internal_error"
    async with test_session_factory() as session:
        persisted = await session.get(Ad, draft["id"])
    assert persisted is not None
    assert persisted.title == draft["title"]
    assert persisted.status == AdStatus.DRAFT


async def test_owner_deletes_only_selected_draft_and_related_records_remain(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    draft = await create_owned_draft(
        api_client,
        test_session_factory,
        department,
        province,
    )
    other = await create_owned_draft(
        api_client,
        test_session_factory,
        department,
        province,
    )
    async with test_session_factory() as session:
        advertiser_id = await session.scalar(
            select(Advertiser.id).where(Advertiser.email == ACCOUNT_A["email"])
        )
        count_before = await session.scalar(select(func.count()).select_from(Ad))

    response = await api_client.delete(
        f"/api/v1/advertiser/ads/{draft['id']}",
        headers=csrf_headers(api_client),
    )

    assert response.status_code == 204
    assert response.content == b""
    async with test_session_factory() as session:
        assert await session.get(Ad, draft["id"]) is None
        assert await session.get(Ad, other["id"]) is not None
        assert await session.get(Advertiser, advertiser_id) is not None
        assert await session.get(Department, department.id) is not None
        assert await session.get(Province, province.id) is not None
        count_after = await session.scalar(select(func.count()).select_from(Ad))
    assert count_after == count_before - 1

    private_detail = await api_client.get(f"/api/v1/advertiser/ads/{draft['id']}")
    edit_attempt = await api_client.put(
        f"/api/v1/advertiser/ads/{draft['id']}",
        json=update_payload(draft, department, province),
        headers=csrf_headers(api_client),
    )
    assert private_detail.status_code == 404
    assert edit_attempt.status_code == 404


async def test_delete_rejects_other_owner_demo_and_missing_uniformly(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    draft = await create_owned_draft(
        api_client,
        test_session_factory,
        department,
        province,
    )
    demo = Ad(
        source=AdSource.DEMO,
        status=AdStatus.PUBLIC,
        category=AdCategory.SERVICIOS,
        title="Demo protegido ante borrado",
        description="Descripción válida para comprobar que el demo no puede eliminarse.",
        department_id=department.id,
        province_id=province.id,
        contact_name="Contacto demo",
        contact_email="demo-delete@example.com",
    )
    async with test_session_factory() as session, session.begin():
        session.add(demo)
        await session.flush()
        demo_id = demo.id

    api_client.cookies.clear()
    await authenticate(api_client, ACCOUNT_B)
    other_owner = await api_client.delete(
        f"/api/v1/advertiser/ads/{draft['id']}",
        headers=csrf_headers(api_client),
    )
    demo_response = await api_client.delete(
        f"/api/v1/advertiser/ads/{demo_id}",
        headers=csrf_headers(api_client),
    )
    missing = await api_client.delete(
        "/api/v1/advertiser/ads/00000000-0000-0000-0000-000000000001",
        headers=csrf_headers(api_client),
    )

    assert other_owner.status_code == 404
    assert demo_response.status_code == 404
    assert missing.status_code == 404
    assert other_owner.json() == demo_response.json() == missing.json()
    assert missing.json()["error"]["code"] == "ad_not_available"
    async with test_session_factory() as session:
        persisted_draft = await session.get(Ad, draft["id"])
        persisted_demo = await session.get(Ad, demo_id)
    assert persisted_draft is not None
    assert persisted_draft.status == AdStatus.DRAFT
    assert persisted_demo is not None
    assert persisted_demo.source == AdSource.DEMO


async def test_delete_rejects_public_ad_and_changed_draft_state(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    public = await api_client.post(
        "/api/v1/advertiser/ads",
        json=ad_payload(department, province),
        headers=csrf_headers(api_client),
    )
    assert public.status_code == 201
    public_body = public.json()
    async with test_session_factory() as session, session.begin():
        persisted_public = await session.get(Ad, public_body["id"])
        assert persisted_public is not None
        persisted_public.status = AdStatus.PUBLIC

    public_response = await api_client.delete(
        f"/api/v1/advertiser/ads/{public_body['id']}",
        headers=csrf_headers(api_client),
    )
    assert public_response.status_code == 409
    assert public_response.json()["error"]["code"] == "ad_not_deletable"

    draft = await create_owned_draft(
        api_client,
        test_session_factory,
        department,
        province,
    )
    async with test_session_factory() as session, session.begin():
        changed = await session.get(Ad, draft["id"])
        assert changed is not None
        changed.status = AdStatus.PUBLIC

    changed_response = await api_client.delete(
        f"/api/v1/advertiser/ads/{draft['id']}",
        headers=csrf_headers(api_client),
    )
    assert changed_response.status_code == 409
    assert changed_response.json()["error"]["code"] == "ad_not_deletable"
    async with test_session_factory() as session:
        persisted_public = await session.get(Ad, public_body["id"])
        persisted_changed = await session.get(Ad, draft["id"])
    assert persisted_public is not None
    assert persisted_public.status == AdStatus.PUBLIC
    assert persisted_changed is not None
    assert persisted_changed.status == AdStatus.PUBLIC


async def test_delete_requires_session_and_csrf_without_mutating_draft(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    draft = await create_owned_draft(
        api_client,
        test_session_factory,
        department,
        province,
    )

    without_csrf = await api_client.delete(
        f"/api/v1/advertiser/ads/{draft['id']}"
    )
    assert without_csrf.status_code == 403

    api_client.cookies.clear()
    without_session = await api_client.delete(
        f"/api/v1/advertiser/ads/{draft['id']}"
    )
    assert without_session.status_code == 401
    async with test_session_factory() as session:
        persisted = await session.get(Ad, draft["id"])
    assert persisted is not None
    assert persisted.status == AdStatus.DRAFT


async def test_repeated_delete_reports_unavailable_after_first_success(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    draft = await create_owned_draft(
        api_client,
        test_session_factory,
        department,
        province,
    )
    headers = csrf_headers(api_client)

    first = await api_client.delete(
        f"/api/v1/advertiser/ads/{draft['id']}",
        headers=headers,
    )
    second = await api_client.delete(
        f"/api/v1/advertiser/ads/{draft['id']}",
        headers=headers,
    )

    assert first.status_code == 204
    assert second.status_code == 404
    assert second.json()["error"]["code"] == "ad_not_available"


async def test_delete_failure_rolls_back_without_false_success(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
    monkeypatch: Any,
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    draft = await create_owned_draft(
        api_client,
        test_session_factory,
        department,
        province,
    )

    async def fail_delete(_repository: AdRepository, _ad: Ad) -> None:
        raise RuntimeError("simulated delete failure")

    monkeypatch.setattr(AdRepository, "delete", fail_delete)
    async with AsyncClient(
        transport=ASGITransport(app=app, raise_app_exceptions=False),
        base_url="http://test",
        cookies=api_client.cookies,
    ) as failure_client:
        response = await failure_client.delete(
            f"/api/v1/advertiser/ads/{draft['id']}",
            headers=csrf_headers(api_client),
        )

    assert response.status_code == 500
    assert response.json()["error"]["code"] == "internal_error"
    async with test_session_factory() as session:
        persisted = await session.get(Ad, draft["id"])
    assert persisted is not None
    assert persisted.status == AdStatus.DRAFT


async def test_owner_withdraws_active_ad_without_changing_payment_or_expiration(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    draft = await create_owned_draft(
        api_client,
        test_session_factory,
        department,
        province,
    )
    published_at = datetime.now(UTC) - timedelta(days=2)
    expires_at = published_at + timedelta(days=15)
    async with test_session_factory() as session, session.begin():
        ad = await session.get(Ad, draft["id"])
        assert ad is not None
        ad.status = AdStatus.PUBLIC
        ad.published_at = published_at
        ad.expires_at = expires_at

    withdrawn = await api_client.post(
        f"/api/v1/advertiser/ads/{draft['id']}/withdraw",
        headers=csrf_headers(api_client),
    )

    assert withdrawn.status_code == 200
    body = withdrawn.json()
    assert body["status"] == "WITHDRAWN"
    assert body["withdrawn_at"] is not None
    assert body["published_at"] == published_at.isoformat().replace("+00:00", "Z")
    assert body["expires_at"] == expires_at.isoformat().replace("+00:00", "Z")
    assert body["expiry_status"] == "NOT_APPLICABLE"
    assert body["removal_reason"] is None
    assert body["retired_at"] is None

    private_detail = await api_client.get(
        f"/api/v1/advertiser/ads/{draft['id']}"
    )
    public_detail = await api_client.get(f"/api/v1/ads/{draft['id']}")
    public_list = await api_client.get("/api/v1/ads")
    assert private_detail.status_code == 200
    assert private_detail.json()["status"] == "WITHDRAWN"
    assert public_detail.status_code == 404
    assert draft["id"] not in {item["id"] for item in public_list.json()["items"]}

    repeated = await api_client.post(
        f"/api/v1/advertiser/ads/{draft['id']}/withdraw",
        headers=csrf_headers(api_client),
    )
    delete_attempt = await api_client.delete(
        f"/api/v1/advertiser/ads/{draft['id']}",
        headers=csrf_headers(api_client),
    )
    payment_attempt = await api_client.post(
        f"/api/v1/advertiser/ads/{draft['id']}/payment-simulations",
        headers=csrf_headers(api_client),
    )
    assert repeated.status_code == 409
    assert repeated.json()["error"]["code"] == "ad_not_withdrawable"
    assert delete_attempt.status_code == 409
    assert payment_attempt.status_code == 409

    async with test_session_factory() as session:
        persisted = await session.get(Ad, draft["id"])
        payment_count = await session.scalar(
            select(func.count()).select_from(SimulatedPayment)
        )
    assert persisted is not None
    assert persisted.status == AdStatus.WITHDRAWN
    assert persisted.published_at == published_at
    assert persisted.expires_at == expires_at
    assert persisted.withdrawn_at is not None
    assert payment_count == 0


async def test_withdraw_rejects_expired_other_owner_missing_and_missing_csrf(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    draft = await create_owned_draft(
        api_client,
        test_session_factory,
        department,
        province,
    )
    async with test_session_factory() as session, session.begin():
        ad = await session.get(Ad, draft["id"])
        assert ad is not None
        ad.status = AdStatus.PUBLIC
        ad.published_at = datetime.now(UTC) - timedelta(days=16)
        ad.expires_at = ad.published_at + timedelta(days=15)

    expired = await api_client.post(
        f"/api/v1/advertiser/ads/{draft['id']}/withdraw",
        headers=csrf_headers(api_client),
    )
    without_csrf = await api_client.post(
        f"/api/v1/advertiser/ads/{draft['id']}/withdraw"
    )
    assert expired.status_code == 409
    assert expired.json()["error"]["code"] == "ad_not_withdrawable"
    assert without_csrf.status_code == 403

    api_client.cookies.clear()
    await authenticate(api_client, ACCOUNT_B)
    other_owner = await api_client.post(
        f"/api/v1/advertiser/ads/{draft['id']}/withdraw",
        headers=csrf_headers(api_client),
    )
    missing = await api_client.post(
        "/api/v1/advertiser/ads/00000000-0000-0000-0000-000000000001/withdraw",
        headers=csrf_headers(api_client),
    )
    assert other_owner.status_code == 404
    assert missing.status_code == 404
    assert other_owner.json() == missing.json()

    async with test_session_factory() as session:
        persisted = await session.get(Ad, draft["id"])
    assert persisted is not None
    assert persisted.status == AdStatus.PUBLIC
    assert persisted.withdrawn_at is None


async def test_simulated_payment_confirms_and_publishes_atomically(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    draft = await create_owned_draft(
        api_client,
        test_session_factory,
        department,
        province,
    )
    headers = csrf_headers(api_client)

    started = await api_client.post(
        f"/api/v1/advertiser/ads/{draft['id']}/payment-simulations",
        headers=headers,
    )
    repeated_start = await api_client.post(
        f"/api/v1/advertiser/ads/{draft['id']}/payment-simulations",
        headers=headers,
    )

    assert started.status_code == 201
    assert repeated_start.status_code == 200
    payment = started.json()
    assert repeated_start.json()["id"] == payment["id"]
    assert payment["amount"] == 5.0
    assert payment["currency"] == "PEN"
    assert payment["status"] == "PENDING"
    assert "no se realizará ningún cobro real" in payment["demonstration_notice"]

    confirmed = await api_client.post(
        f"/api/v1/advertiser/ads/{draft['id']}/payment-simulations/"
        f"{payment['id']}/confirm",
        headers=headers,
    )

    assert confirmed.status_code == 200
    body = confirmed.json()
    assert body["payment"]["status"] == "CONFIRMED"
    assert body["payment"]["decided_at"] is not None
    assert body["ad"]["status"] == "PUBLIC"
    assert body["ad"]["published_at"] is not None
    assert body["ad"]["expires_at"] is not None
    assert body["ad"]["remaining_days"] == 15
    assert body["ad"]["expiry_status"] == "ACTIVE"

    async with test_session_factory() as session:
        persisted_ad = await session.get(Ad, draft["id"])
        persisted_payment = await session.get(SimulatedPayment, payment["id"])
        confirmed_count = await session.scalar(
            select(func.count())
            .select_from(SimulatedPayment)
            .where(
                SimulatedPayment.ad_id == persisted_ad.id,
                SimulatedPayment.status == PaymentStatus.CONFIRMED,
            )
        )
    assert persisted_ad is not None
    assert persisted_payment is not None
    assert persisted_ad.status == AdStatus.PUBLIC
    assert persisted_ad.published_at == persisted_payment.decided_at
    assert persisted_ad.expires_at - persisted_ad.published_at == timedelta(days=15)
    assert confirmed_count == 1

    public_detail = await api_client.get(f"/api/v1/ads/{draft['id']}")
    public_search = await api_client.get(
        "/api/v1/ads",
        params={
            "department_id": department.id,
            "province_id": province.id,
            "category": draft["category"],
        },
    )
    assert public_detail.status_code == 200
    assert draft["id"] in {item["id"] for item in public_search.json()["items"]}

    duplicate = await api_client.post(
        f"/api/v1/advertiser/ads/{draft['id']}/payment-simulations",
        headers=headers,
    )
    assert duplicate.status_code == 409
    assert duplicate.json()["error"]["code"] == "already_published"


async def test_expiration_summary_is_private_exclusive_and_keeps_expired_ads(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    now = datetime.now(UTC)

    async with test_session_factory() as session, session.begin():
        owner_id = await session.scalar(
            select(Advertiser.id).where(Advertiser.email == ACCOUNT_A["email"])
        )
        assert owner_id is not None
        ads = []
        for title, expires_at in (
            ("Anuncio activo HU-07", now + timedelta(days=5)),
            ("Anuncio próximo HU-07", now + timedelta(days=3)),
            ("Anuncio vencido HU-07", now - timedelta(seconds=1)),
        ):
            ads.append(
                Ad(
                    owner_advertiser_id=owner_id,
                    source=AdSource.ADVERTISER,
                    status=AdStatus.PUBLIC,
                    category=AdCategory.SERVICIOS,
                    title=title,
                    description="Descripción válida para comprobar el resumen de vigencias.",
                    department_id=department.id,
                    province_id=province.id,
                    contact_name="Contacto HU-07",
                    contact_email="hu07@example.com",
                    published_at=expires_at - timedelta(days=15),
                    expires_at=expires_at,
                )
            )
        session.add_all(ads)

    summary = await api_client.get("/api/v1/advertiser/ads/expiration-summary")
    private_list = await api_client.get("/api/v1/advertiser/ads")
    public_expired = await api_client.get(f"/api/v1/ads/{ads[2].id}")

    assert summary.status_code == 200
    assert summary.json() == {"active": 1, "expiring_soon": 1, "expired": 1}
    expired = next(
        item for item in private_list.json()["items"] if item["id"] == str(ads[2].id)
    )
    assert expired["expiry_status"] == "EXPIRED"
    assert expired["remaining_days"] == 0
    assert public_expired.status_code == 404

    api_client.cookies.clear()
    anonymous_summary = await api_client.get(
        "/api/v1/advertiser/ads/expiration-summary"
    )
    assert anonymous_summary.status_code == 401
    await authenticate(api_client, ACCOUNT_B)
    other_summary = await api_client.get("/api/v1/advertiser/ads/expiration-summary")
    assert other_summary.json() == {"active": 0, "expiring_soon": 0, "expired": 0}


async def test_cancelled_simulation_keeps_draft_and_allows_retry(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    draft = await create_owned_draft(
        api_client,
        test_session_factory,
        department,
        province,
    )
    headers = csrf_headers(api_client)
    started = await api_client.post(
        f"/api/v1/advertiser/ads/{draft['id']}/payment-simulations",
        headers=headers,
    )
    payment_id = started.json()["id"]

    cancelled = await api_client.post(
        f"/api/v1/advertiser/ads/{draft['id']}/payment-simulations/"
        f"{payment_id}/cancel",
        headers=headers,
    )
    cancelled_again = await api_client.post(
        f"/api/v1/advertiser/ads/{draft['id']}/payment-simulations/"
        f"{payment_id}/cancel",
        headers=headers,
    )
    retried = await api_client.post(
        f"/api/v1/advertiser/ads/{draft['id']}/payment-simulations",
        headers=headers,
    )

    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "CANCELLED"
    assert cancelled_again.status_code == 200
    assert retried.status_code == 201
    assert retried.json()["id"] != payment_id
    assert retried.json()["status"] == "PENDING"
    private = await api_client.get(f"/api/v1/advertiser/ads/{draft['id']}")
    public = await api_client.get(f"/api/v1/ads/{draft['id']}")
    assert private.json()["status"] == "DRAFT"
    assert private.json()["published_at"] is None
    assert public.status_code == 404

    async with test_session_factory() as session:
        attempts = list(
            await session.scalars(
                select(SimulatedPayment)
                .where(SimulatedPayment.ad_id == draft["id"])
                .order_by(SimulatedPayment.created_at)
            )
        )
    assert [attempt.status for attempt in attempts] == [
        PaymentStatus.CANCELLED,
        PaymentStatus.PENDING,
    ]


async def test_payment_requires_owner_csrf_and_current_ad_version(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    draft = await create_owned_draft(
        api_client,
        test_session_factory,
        department,
        province,
    )

    without_csrf = await api_client.post(
        f"/api/v1/advertiser/ads/{draft['id']}/payment-simulations"
    )
    assert without_csrf.status_code == 403

    started = await api_client.post(
        f"/api/v1/advertiser/ads/{draft['id']}/payment-simulations",
        headers=csrf_headers(api_client),
    )
    payment_id = started.json()["id"]
    async with test_session_factory() as session, session.begin():
        ad = await session.get(Ad, draft["id"])
        assert ad is not None
        ad.updated_at = datetime.now(UTC) + timedelta(seconds=1)

    stale = await api_client.post(
        f"/api/v1/advertiser/ads/{draft['id']}/payment-simulations/"
        f"{payment_id}/confirm",
        headers=csrf_headers(api_client),
    )
    assert stale.status_code == 409
    assert stale.json()["error"]["code"] == "payment_conflict"

    refreshed = await api_client.post(
        f"/api/v1/advertiser/ads/{draft['id']}/payment-simulations",
        headers=csrf_headers(api_client),
    )
    assert refreshed.status_code == 201
    assert refreshed.json()["id"] != payment_id

    api_client.cookies.clear()
    await authenticate(api_client, ACCOUNT_B)
    other_owner = await api_client.post(
        f"/api/v1/advertiser/ads/{draft['id']}/payment-simulations",
        headers=csrf_headers(api_client),
    )
    assert other_owner.status_code == 404
    assert other_owner.json()["error"]["code"] == "ad_not_available"


async def test_concurrent_confirms_create_one_publication(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    draft = await create_owned_draft(
        api_client,
        test_session_factory,
        department,
        province,
    )
    started = await api_client.post(
        f"/api/v1/advertiser/ads/{draft['id']}/payment-simulations",
        headers=csrf_headers(api_client),
    )
    payment_id = started.json()["id"]
    path = (
        f"/api/v1/advertiser/ads/{draft['id']}/payment-simulations/"
        f"{payment_id}/confirm"
    )
    cookies = api_client.cookies
    headers = csrf_headers(api_client)

    async with (
        AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
            cookies=cookies,
        ) as first_client,
        AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
            cookies=cookies,
        ) as second_client,
    ):
        first, second = await asyncio.gather(
            first_client.post(path, headers=headers),
            second_client.post(path, headers=headers),
        )

    assert sorted([first.status_code, second.status_code]) == [200, 409]
    async with test_session_factory() as session:
        ad = await session.get(Ad, draft["id"])
        confirmed_count = await session.scalar(
            select(func.count())
            .select_from(SimulatedPayment)
            .where(
                SimulatedPayment.ad_id == ad.id,
                SimulatedPayment.status == PaymentStatus.CONFIRMED,
            )
        )
    assert ad is not None
    assert ad.status == AdStatus.PUBLIC
    assert ad.published_at is not None
    assert confirmed_count == 1


async def test_confirmation_failure_rolls_back_payment_and_publication(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
    monkeypatch: Any,
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    draft = await create_owned_draft(
        api_client,
        test_session_factory,
        department,
        province,
    )
    started = await api_client.post(
        f"/api/v1/advertiser/ads/{draft['id']}/payment-simulations",
        headers=csrf_headers(api_client),
        json={
            "amount": 999,
            "currency": "USD",
            "advertiser_id": "00000000-0000-0000-0000-000000000001",
            "status": "CONFIRMED",
        },
    )
    assert started.status_code == 201
    assert started.json()["amount"] == 5.0
    assert started.json()["currency"] == "PEN"
    payment_id = started.json()["id"]

    async def fail_flush(_repository: AdRepository) -> None:
        raise RuntimeError("simulated confirmation failure")

    monkeypatch.setattr(AdRepository, "flush", fail_flush)
    async with AsyncClient(
        transport=ASGITransport(app=app, raise_app_exceptions=False),
        base_url="http://test",
        cookies=api_client.cookies,
    ) as failure_client:
        failed = await failure_client.post(
            f"/api/v1/advertiser/ads/{draft['id']}/payment-simulations/"
            f"{payment_id}/confirm",
            headers=csrf_headers(api_client),
            json={"status": "CONFIRMED", "amount": 1},
        )

    assert failed.status_code == 500
    assert failed.json()["error"]["code"] == "internal_error"
    async with test_session_factory() as session:
        ad = await session.get(Ad, draft["id"])
        payment = await session.get(SimulatedPayment, payment_id)
    assert ad is not None
    assert payment is not None
    assert ad.status == AdStatus.DRAFT
    assert ad.published_at is None
    assert payment.status == PaymentStatus.PENDING
    assert payment.decided_at is None


async def test_deleting_draft_cascades_its_simulated_attempts(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    draft = await create_owned_draft(
        api_client,
        test_session_factory,
        department,
        province,
    )
    started = await api_client.post(
        f"/api/v1/advertiser/ads/{draft['id']}/payment-simulations",
        headers=csrf_headers(api_client),
    )
    payment_id = started.json()["id"]

    deleted = await api_client.delete(
        f"/api/v1/advertiser/ads/{draft['id']}",
        headers=csrf_headers(api_client),
    )

    assert deleted.status_code == 204
    async with test_session_factory() as session:
        assert await session.get(Ad, draft["id"]) is None
        assert await session.get(SimulatedPayment, payment_id) is None
