import uuid

from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from seed.seed_demo import seed_locations


async def test_location_catalog_is_public_and_scoped_by_department(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    async with test_session_factory.begin() as session:
        await seed_locations(session)
        await seed_locations(session)

    departments_response = await api_client.get("/api/v1/locations/departments")
    assert departments_response.status_code == 200
    departments = {item["name"]: item["id"] for item in departments_response.json()}
    assert len(departments) == 25
    assert set(departments) == {
        "Amazonas", "Áncash", "Apurímac", "Arequipa", "Ayacucho", "Cajamarca",
        "Callao", "Cusco", "Huancavelica", "Huánuco", "Ica", "Junín", "La Libertad",
        "Lambayeque", "Lima", "Loreto", "Madre de Dios", "Moquegua", "Pasco",
        "Piura", "Puno", "San Martín", "Tacna", "Tumbes", "Ucayali",
    }
    assert departments["Ayacucho"] == "9aa7e758-3bed-5079-9e14-ed26e3ba62d2"
    assert departments["Ayacucho"] != departments["Cusco"]

    provinces = {}
    for name, department_id in departments.items():
        response = await api_client.get(f"/api/v1/locations/departments/{department_id}/provinces")
        assert response.status_code == 200
        provinces[name] = {item["name"]: item for item in response.json()}
        assert 1 <= len(provinces[name]) <= 4
        assert all(item["department_id"] == department_id for item in provinces[name].values())

    assert sum(len(items) for items in provinces.values()) == 74
    assert set(provinces["Ayacucho"]) == {"Huamanga", "Huanta", "La Mar"}
    assert provinces["Ayacucho"]["Huamanga"]["id"] == "a0eacd4c-99cf-53c0-9d51-016f66d57256"
    assert provinces["Ayacucho"]["Huamanga"]["principal_city"] == "Ayacucho"
    assert "Cusco" in provinces["Cusco"]
    assert "Huaral" in provinces["Lima"]
    assert set(provinces["Callao"]) == {"Callao"}
    assert provinces["Ucayali"]["Coronel Portillo"]["principal_city"] == "Pucallpa"
    assert provinces["Loreto"]["Maynas"]["principal_city"] == "Iquitos"

    empty_search = await api_client.get(
        "/api/v1/ads",
        params={
            "department_id": departments["Ucayali"],
            "province_id": provinces["Ucayali"]["Coronel Portillo"]["id"],
        },
    )
    assert empty_search.status_code == 200
    assert empty_search.json()["total_items"] == 0

    missing_response = await api_client.get(
        f"/api/v1/locations/departments/{uuid.uuid4()}/provinces"
    )
    assert missing_response.status_code == 404
    assert missing_response.json()["error"]["message"] == "Departamento no disponible."
