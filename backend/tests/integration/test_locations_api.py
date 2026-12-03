import uuid
from collections.abc import AsyncIterator

from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.database.session import get_session
from app.main import app
from seed.seed_demo import seed


async def test_location_catalog_is_public_and_scoped_by_department(
    clean_database: None,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    await seed(test_session_factory)

    async def override_session() -> AsyncIterator[AsyncSession]:
        async with test_session_factory() as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as client:
            departments_response = await client.get("/api/v1/locations/departments")
            departments = departments_response.json()
            ayacucho = next(
                item for item in departments if item["name"] == "Ayacucho"
            )
            provinces_response = await client.get(
                f"/api/v1/locations/departments/{departments[0]['id']}/provinces"
            )
            ayacucho_provinces_response = await client.get(
                f"/api/v1/locations/departments/{ayacucho['id']}/provinces"
            )
            missing_response = await client.get(
                f"/api/v1/locations/departments/{uuid.uuid4()}/provinces"
            )
    finally:
        app.dependency_overrides.clear()

    assert departments_response.status_code == 200
    assert {item["name"] for item in departments} == {
        "Arequipa",
        "Ayacucho",
        "Huancavelica",
        "Junín",
        "Lima",
        "San Martín",
    }
    assert provinces_response.status_code == 200
    assert len(provinces_response.json()) == 2
    assert all(
        item["department_id"] == departments[0]["id"]
        for item in provinces_response.json()
    )
    assert ayacucho_provinces_response.status_code == 200
    assert {
        item["name"] for item in ayacucho_provinces_response.json()
    } == {"Huamanga", "Huanta"}
    assert missing_response.status_code == 404
    assert missing_response.json()["error"]["message"] == "Departamento no disponible."
