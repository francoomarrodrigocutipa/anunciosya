import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

import pytest_asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.ads.models import Ad, AdCategory, AdSource, AdStatus
from app.auth.models import Advertiser
from app.locations.models import Department, Province


@dataclass(frozen=True)
class SearchRecords:
    department_a: Department
    department_b: Department
    province_a1: Province
    province_a2: Province
    province_b1: Province
    tied_demo_id: uuid.UUID
    newest_demo_id: uuid.UUID
    older_demo_id: uuid.UUID
    draft_id: uuid.UUID


@pytest_asyncio.fixture
async def search_records(
    clean_database: None,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> SearchRecords:
    department_a = Department(code="SEARCH-A", name="Departamento A")
    department_b = Department(code="SEARCH-B", name="Departamento B")
    advertiser = Advertiser(
        email="search-owner@example.invalid",
        password_hash="fixture-hash",
    )
    async with test_session_factory() as session, session.begin():
        session.add_all([department_a, department_b, advertiser])
        await session.flush()
        province_a1 = Province(
            department_id=department_a.id,
            code="SEARCH-A1",
            name="Provincia A1",
        )
        province_a2 = Province(
            department_id=department_a.id,
            code="SEARCH-A2",
            name="Provincia A2",
        )
        province_b1 = Province(
            department_id=department_b.id,
            code="SEARCH-B1",
            name="Provincia B1",
        )
        session.add_all([province_a1, province_a2, province_b1])
        await session.flush()

        now = datetime.now(UTC)
        newest_demo = Ad(
            id=uuid.UUID("00000000-0000-0000-0000-000000000002"),
            source=AdSource.DEMO,
            status=AdStatus.PUBLIC,
            category=AdCategory.LABORAL,
            title="Trabajo reciente en A1",
            description="Descripción válida del trabajo público más reciente.",
            department_id=department_a.id,
            province_id=province_a1.id,
            contact_name="Contacto demo",
            contact_email="newest@example.invalid",
            created_at=now,
        )
        tied_demo = Ad(
            id=uuid.UUID("00000000-0000-0000-0000-000000000003"),
            source=AdSource.DEMO,
            status=AdStatus.PUBLIC,
            category=AdCategory.COMERCIAL,
            title="Oferta comercial reciente",
            description="Descripción válida de la oferta comercial pública reciente.",
            department_id=department_a.id,
            province_id=province_a2.id,
            contact_name="Contacto demo",
            contact_email="tied@example.invalid",
            created_at=now,
        )
        older_demo = Ad(
            source=AdSource.DEMO,
            status=AdStatus.PUBLIC,
            category=AdCategory.LABORAL,
            title="Trabajo anterior en A2",
            description="Descripción válida del trabajo público anterior.",
            department_id=department_a.id,
            province_id=province_a2.id,
            contact_name="Contacto demo",
            contact_email="older@example.invalid",
            created_at=now - timedelta(days=1),
        )
        service_demo = Ad(
            source=AdSource.DEMO,
            status=AdStatus.PUBLIC,
            category=AdCategory.SERVICIOS,
            title="Servicio público en B1",
            description="Descripción válida del servicio público de demostración.",
            department_id=department_b.id,
            province_id=province_b1.id,
            contact_name="Contacto demo",
            contact_phone="999999999",
            created_at=now - timedelta(days=2),
        )
        draft = Ad(
            owner_advertiser_id=advertiser.id,
            source=AdSource.ADVERTISER,
            status=AdStatus.DRAFT,
            category=AdCategory.LABORAL,
            title="Borrador coincidente en A1",
            description="Descripción de un borrador coincidente que nunca debe ser público.",
            department_id=department_a.id,
            province_id=province_a1.id,
            contact_name="Contacto privado",
            contact_email="private@example.invalid",
            created_at=now + timedelta(days=1),
        )
        session.add_all([newest_demo, tied_demo, older_demo, service_demo, draft])
        await session.flush()

    return SearchRecords(
        department_a=department_a,
        department_b=department_b,
        province_a1=province_a1,
        province_a2=province_a2,
        province_b1=province_b1,
        tied_demo_id=tied_demo.id,
        newest_demo_id=newest_demo.id,
        older_demo_id=older_demo.id,
        draft_id=draft.id,
    )


async def test_public_search_is_anonymous_ordered_and_excludes_drafts(
    api_client: AsyncClient,
    search_records: SearchRecords,
) -> None:
    response = await api_client.get("/api/v1/ads")

    assert response.status_code == 200
    body = response.json()
    assert body["page"] == 1
    assert body["page_size"] == 20
    assert body["total_items"] == 4
    assert body["total_pages"] == 1
    ids = [item["id"] for item in body["items"]]
    assert ids[:2] == [
        str(search_records.tied_demo_id),
        str(search_records.newest_demo_id),
    ]
    assert str(search_records.draft_id) not in ids
    assert "contact_email" not in body["items"][0]
    assert "description" not in body["items"][0]


async def test_public_search_combines_location_and_category_filters(
    api_client: AsyncClient,
    search_records: SearchRecords,
) -> None:
    response = await api_client.get(
        "/api/v1/ads",
        params={
            "department_id": search_records.department_a.id,
            "province_id": search_records.province_a1.id,
            "category": "LABORAL",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["total_items"] == 1
    assert body["items"][0]["id"] == str(search_records.newest_demo_id)
    assert body["items"][0]["department"]["id"] == str(
        search_records.department_a.id
    )
    assert body["items"][0]["province"]["id"] == str(search_records.province_a1.id)
    assert body["items"][0]["category"] == "LABORAL"


async def test_keywords_match_title_and_description_with_public_filters(
    api_client: AsyncClient,
    search_records: SearchRecords,
) -> None:
    response = await api_client.get(
        "/api/v1/ads",
        params={
            "q": "   a1 DESCRIPCION  ",
            "department_id": search_records.department_a.id,
            "category": "LABORAL",
            "page_size": 1,
        },
    )
    assert response.status_code == 200
    assert response.json()["total_items"] == 1
    assert [item["id"] for item in response.json()["items"]] == [
        str(search_records.newest_demo_id)
    ]

    literal = await api_client.get("/api/v1/ads", params={"q": "%_"})
    assert literal.status_code == 200
    assert literal.json()["total_items"] == 0

    blank = await api_client.get("/api/v1/ads", params={"q": " \t "})
    assert blank.status_code == 200
    assert blank.json()["total_items"] == 4


async def test_public_search_supports_each_individual_filter(
    api_client: AsyncClient,
    search_records: SearchRecords,
) -> None:
    by_department = await api_client.get(
        "/api/v1/ads",
        params={"department_id": search_records.department_a.id},
    )
    by_category = await api_client.get(
        "/api/v1/ads",
        params={"category": "SERVICIOS"},
    )

    assert by_department.status_code == 200
    assert by_department.json()["total_items"] == 3
    assert all(
        item["department"]["id"] == str(search_records.department_a.id)
        for item in by_department.json()["items"]
    )
    assert by_category.status_code == 200
    assert by_category.json()["total_items"] == 1
    assert by_category.json()["items"][0]["category"] == "SERVICIOS"


async def test_public_search_rejects_incompatible_or_orphan_province(
    api_client: AsyncClient,
    search_records: SearchRecords,
) -> None:
    incompatible = await api_client.get(
        "/api/v1/ads",
        params={
            "department_id": search_records.department_a.id,
            "province_id": search_records.province_b1.id,
        },
    )
    orphan = await api_client.get(
        "/api/v1/ads",
        params={"province_id": search_records.province_a1.id},
    )

    assert incompatible.status_code == 422
    assert "province_id" in incompatible.json()["error"]["fields"]
    assert orphan.status_code == 422
    assert "department_id" in orphan.json()["error"]["fields"]


async def test_public_search_rejects_malformed_filters(
    api_client: AsyncClient,
    search_records: SearchRecords,
) -> None:
    invalid_department = await api_client.get(
        "/api/v1/ads",
        params={"department_id": "no-es-un-uuid"},
    )
    invalid_category = await api_client.get(
        "/api/v1/ads",
        params={"category": "OTRA"},
    )
    for query in ("a" * 121, "\x00"):
        invalid_query = await api_client.get("/api/v1/ads", params={"q": query})
        assert invalid_query.status_code == 422
        assert "query.q" in invalid_query.json()["error"]["fields"]

    assert invalid_department.status_code == 422
    assert "query.department_id" in invalid_department.json()["error"]["fields"]
    assert invalid_category.status_code == 422
    assert "query.category" in invalid_category.json()["error"]["fields"]


async def test_public_search_paginates_and_handles_page_out_of_range(
    api_client: AsyncClient,
    search_records: SearchRecords,
) -> None:
    first = await api_client.get("/api/v1/ads", params={"page": 1, "page_size": 1})
    second = await api_client.get("/api/v1/ads", params={"page": 2, "page_size": 1})
    outside = await api_client.get(
        "/api/v1/ads",
        params={"page": 99, "page_size": 1},
    )

    assert first.status_code == 200
    assert first.json()["total_pages"] == 4
    assert first.json()["items"][0]["id"] == str(search_records.tied_demo_id)
    assert second.status_code == 200
    assert second.json()["items"][0]["id"] == str(search_records.newest_demo_id)
    assert outside.status_code == 200
    assert outside.json()["page"] == 99
    assert outside.json()["items"] == []
    assert outside.json()["total_items"] == 4


async def test_public_search_enforces_page_size_and_reports_empty_results(
    api_client: AsyncClient,
    search_records: SearchRecords,
) -> None:
    too_large = await api_client.get("/api/v1/ads", params={"page_size": 21})
    empty = await api_client.get(
        "/api/v1/ads",
        params={
            "department_id": search_records.department_b.id,
            "category": "COMERCIAL",
        },
    )

    assert too_large.status_code == 422
    assert empty.status_code == 200
    assert empty.json()["items"] == []
    assert empty.json()["total_items"] == 0
    assert empty.json()["total_pages"] == 0
