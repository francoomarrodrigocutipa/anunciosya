import asyncio

from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.main import app
from tests.integration.test_advertiser_ads import (
    ACCOUNT_A,
    ACCOUNT_B,
    ad_payload,
    add_locations,
    authenticate,
    csrf_headers,
)

PROFILE = "/api/v1/advertiser/profile"
CONTACTS = f"{PROFILE}/contacts"


async def test_contacts_are_private_reusable_and_do_not_change_existing_ads(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    assert (await api_client.get(CONTACTS)).status_code == 401
    await authenticate(api_client, ACCOUNT_A)
    initial = (await api_client.get(CONTACTS)).json()
    assert initial["items"] == []
    assert "login_email" not in initial
    assert ACCOUNT_A["email"] not in str(initial)
    headers = csrf_headers(api_client)

    phone = {"kind": "PHONE", "value": " +51 999-123-456 "}
    assert (await api_client.post(CONTACTS, json=phone)).status_code == 403
    assert (
        await api_client.post(CONTACTS, json={**phone, "value": "inválido"}, headers=headers)
    ).status_code == 422
    assert (
        await api_client.post(CONTACTS, json={"phone": " ", "email": None}, headers=headers)
    ).status_code == 422
    added, duplicate = await asyncio.gather(
        api_client.post(CONTACTS, json=phone, headers=headers),
        api_client.post(CONTACTS, json={"kind": "PHONE", "value": "+51999123456"}, headers=headers),
    )
    assert added.status_code == duplicate.status_code == 200
    assert added.json()["contact_id"] == duplicate.json()["contact_id"]
    saved_phone = added.json()["items"][0]
    assert saved_phone["value"] == saved_phone["phone"] == "+51999123456"
    assert saved_phone["email"] is None

    email = await api_client.post(CONTACTS, json={"email": "Ventas@Example.com"}, headers=headers)
    assert email.status_code == 200
    assert {(item["phone"], item["email"]) for item in email.json()["items"]} == {
        ("+51999123456", None),
        (None, "ventas@example.com"),
    }
    assert (await api_client.get(PROFILE)).json()["profile_contact_email"] == "ventas@example.com"

    paired_payload = {"phone": "+51 999-123-456", "email": "Reservas@Example.com"}
    invalid_pair = await api_client.post(
        CONTACTS, json={**paired_payload, "email": "inválido"}, headers=headers
    )
    assert invalid_pair.status_code == 422
    paired, repeated = await asyncio.gather(
        api_client.post(CONTACTS, json=paired_payload, headers=headers),
        api_client.post(CONTACTS, json=paired_payload, headers=headers),
    )
    assert paired.status_code == repeated.status_code == 200
    contacts = paired.json()
    paired_id = contacts["contact_id"]
    assert paired_id == repeated.json()["contact_id"]
    assert len(contacts["items"]) == 3
    saved_pair = next(item for item in contacts["items"] if item["id"] == paired_id)
    assert saved_pair["phone"] == "+51999123456"
    assert saved_pair["email"] == "reservas@example.com"

    name = await api_client.patch(
        PROFILE,
        headers=headers,
        json={"profile_name": "Restaurante E2E", "expected_updated_at": contacts["updated_at"]},
    )
    assert name.status_code == 200
    assert (await api_client.get(CONTACTS)).json()["items"] == contacts["items"]

    department, province, _ = await add_locations(test_session_factory)
    ad = await api_client.post(
        "/api/v1/advertiser/ads",
        headers=headers,
        json={
            **ad_payload(department, province),
            "contact_name": name.json()["profile_name"],
            "contact_phone": saved_pair["phone"],
            "contact_email": saved_pair["email"],
        },
    )
    assert ad.status_code == 201
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as other:
        await authenticate(other, ACCOUNT_B)
        assert (await other.get(CONTACTS)).json()["items"] == []
        forbidden = await other.delete(f"{CONTACTS}/{paired_id}", headers=csrf_headers(other))
        assert forbidden.status_code == 404

    removed = await api_client.delete(f"{CONTACTS}/{saved_phone['id']}", headers=headers)
    assert removed.status_code == 200
    assert (await api_client.get(PROFILE)).json()["profile_phone"] == "+51999123456"
    removed_pair = await api_client.delete(f"{CONTACTS}/{paired_id}", headers=headers)
    assert removed_pair.status_code == 200
    assert [item["email"] for item in removed_pair.json()["items"]] == ["ventas@example.com"]
    assert (await api_client.get(PROFILE)).json()["profile_phone"] is None
    advertisement = await api_client.get(f"/api/v1/advertiser/ads/{ad.json()['id']}")
    assert advertisement.json()["contact_phone"] == "+51999123456"
    assert advertisement.json()["contact_email"] == "reservas@example.com"


async def test_legacy_profile_updates_keep_the_contact_catalog_in_sync(
    api_client: AsyncClient,
) -> None:
    await authenticate(api_client, ACCOUNT_A)
    headers = csrf_headers(api_client)
    current = (await api_client.get(PROFILE)).json()
    first = await api_client.put(
        PROFILE, headers=headers, json={
            "profile_name": "Restaurante",
            "profile_phone": "+51999123456",
            "profile_contact_email": "ventas@example.com",
            "expected_updated_at": current["updated_at"],
        },
    )
    assert first.status_code == 200
    assert len((await api_client.get(CONTACTS)).json()["items"]) == 2
    updated = await api_client.put(
        PROFILE, headers=headers, json={
            "profile_name": "Restaurante",
            "profile_phone": None,
            "profile_contact_email": "nuevo@example.com",
            "expected_updated_at": first.json()["updated_at"],
        },
    )
    assert updated.status_code == 200
    assert [item["value"] for item in (await api_client.get(CONTACTS)).json()["items"]] == [
        "nuevo@example.com"
    ]
