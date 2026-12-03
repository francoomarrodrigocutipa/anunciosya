import uuid

from httpx import AsyncClient

from tests.conftest import SampleRecords


async def test_public_demo_detail_is_anonymous_and_exposes_publishable_fields(
    api_client: AsyncClient,
    sample_records: SampleRecords,
) -> None:
    response = await api_client.get(
        f"/api/v1/ads/{sample_records.public_demo_id}"
    )

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == str(sample_records.public_demo_id)
    assert body["title"] == "Anuncio público demo"
    assert body["description"].startswith("Descripción válida")
    assert body["category"] == "SERVICIOS"
    assert body["department"]["id"] == str(sample_records.department_id)
    assert body["province"]["id"] == str(sample_records.province_id)
    assert body["contact_name"] == "Contacto demo"
    assert body["contact_email"] == "demo@example.invalid"
    assert "contact_phone" not in body
    assert "owner_advertiser_id" not in body
    assert "source" not in body
    assert "status" not in body


async def test_draft_and_missing_public_details_are_indistinguishable(
    api_client: AsyncClient,
    sample_records: SampleRecords,
) -> None:
    draft = await api_client.get(f"/api/v1/ads/{sample_records.draft_a_id}")
    missing = await api_client.get(f"/api/v1/ads/{uuid.uuid4()}")

    assert draft.status_code == 404
    assert missing.status_code == 404
    assert draft.json() == missing.json()
    assert draft.json()["error"]["message"] == "Anuncio no disponible."
    assert "Borrador anunciante A" not in draft.text
    assert "contact-a@example.invalid" not in draft.text


async def test_public_detail_omits_missing_optional_email(
    api_client: AsyncClient,
    sample_records: SampleRecords,
    test_session_factory,
) -> None:
    from app.ads.models import Ad

    async with test_session_factory() as session, session.begin():
        demo = await session.get(Ad, sample_records.public_demo_id)
        assert demo is not None
        demo.contact_email = None
        demo.contact_phone = "+51000000020"

    response = await api_client.get(
        f"/api/v1/ads/{sample_records.public_demo_id}"
    )

    assert response.status_code == 200
    assert response.json()["contact_phone"] == "+51000000020"
    assert "contact_email" not in response.json()
