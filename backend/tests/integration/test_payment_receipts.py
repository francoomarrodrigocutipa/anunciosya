import asyncio
import uuid
from base64 import b64encode
from collections.abc import AsyncIterator, Callable
from datetime import datetime, timedelta
from io import BytesIO

import pytest
from httpx import ASGITransport, AsyncClient
from PIL import Image
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.ads import receipt_router
from app.ads.models import PaymentReceipt
from app.core.config import get_settings
from app.main import app
from tests.integration.test_advertiser_ads import (
    ACCOUNT_A,
    ACCOUNT_B,
    ad_payload,
    add_locations,
    authenticate,
    create_owned_draft,
    csrf_headers,
    update_payload,
)


@pytest.fixture
def receipt_environment(api_client: AsyncClient) -> None:
    app.dependency_overrides[get_settings] = lambda: get_settings().model_copy(
        update={"environment": "production", "test_payment_simulation": True}
    )


def receipt_body(updated_at: str) -> dict[str, str]:
    with BytesIO() as image:
        Image.new("RGB", (50, 50), "white").save(image, "PNG")
        encoded = b64encode(image.getvalue()).decode("ascii")
    return {
        "image_base64": encoded,
        "operation_reference": " 00000123 ",
        "expected_updated_at": updated_at,
    }


@pytest.mark.usefixtures("receipt_environment")
async def test_receipt_stays_private_and_locks_the_draft(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    ad = await create_owned_draft(api_client, test_session_factory, department, province)
    ad_path = f"/api/v1/advertiser/ads/{ad['id']}"
    payment_path = f"{ad_path}/payment-receipt"
    headers = csrf_headers(api_client)
    summary = (await api_client.get(payment_path)).json()
    assert summary["mode"] == "receipt"
    assert summary["receipt"] is None
    simulation = await api_client.post(f"{ad_path}/payment-simulations", headers=headers)
    assert simulation.status_code == 404

    payload = receipt_body(ad["updated_at"])
    missing_csrf = await api_client.post(payment_path, json=payload)
    assert missing_csrf.status_code == 403
    submission = await api_client.post(payment_path, headers=headers, json=payload)
    assert submission.status_code == 201
    assert submission.json()["receipt"]["operation_reference"] == "00000123"
    assert (await api_client.get(payment_path)).json() == submission.json()
    image = await api_client.get(f"{payment_path}/image")
    assert image.headers["content-type"] == "image/jpeg"
    assert image.headers["cache-control"] == "private, no-store"
    assert image.content.startswith(b"\xff\xd8")
    assert "image_base64" not in submission.text

    ads = (await api_client.get("/api/v1/advertiser/ads")).json()
    assert ads["items"][0]["status"] == "DRAFT"
    assert ads["items"][0]["payment_in_review"] is True
    assert ads["items"][0]["published_at"] is None
    assert ads["items"][0]["expires_at"] is None
    assert (await api_client.delete(ad_path, headers=headers)).status_code == 409
    update = await api_client.put(
        ad_path, headers=headers, json=update_payload(ad, department, province)
    )
    assert update.status_code == 409

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as other:
        assert (await other.get(payment_path)).status_code == 401
        assert (await other.get(f"/api/v1/ads/{ad['id']}")).status_code == 404
        catalog = (await other.get("/api/v1/ads")).json()
        assert ad["id"] not in {item["id"] for item in catalog["items"]}
        await authenticate(other, ACCOUNT_B)
        assert (await other.get(payment_path)).status_code == 404
        assert (await other.get(f"{payment_path}/image")).status_code == 404
        assert (
            await other.post(payment_path, headers=csrf_headers(other), json=payload)
        ).status_code == 404


@pytest.mark.usefixtures("receipt_environment")
async def test_invalid_receipts_allow_retry_and_simultaneous_submissions_are_unique(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    ad = await create_owned_draft(api_client, test_session_factory, department, province)
    path = f"/api/v1/advertiser/ads/{ad['id']}/payment-receipt"
    headers = csrf_headers(api_client)
    payload = receipt_body(ad["updated_at"])
    invalid = await api_client.post(
        path, json={**payload, "image_base64": "bm90IGFuIGltYWdl"}, headers=headers
    )
    assert invalid.status_code == 422
    assert (await api_client.get(path)).json()["receipt"] is None

    async def oversized_body() -> AsyncIterator[bytes]:
        for _ in range(4):
            yield b" " * (1024 * 1024)

    oversized = await api_client.post(
        path, content=oversized_body(), headers={**headers, "Content-Type": "application/json"}
    )
    assert oversized.status_code == 413
    stale = await api_client.post(
        path, json={**payload, "expected_updated_at": "2020-01-01T00:00:00Z"}, headers=headers
    )
    assert stale.status_code == 409
    responses = await asyncio.gather(
        api_client.post(path, json=payload, headers=headers),
        api_client.post(path, json=payload, headers=headers),
    )
    assert sorted(response.status_code for response in responses) == [201, 409]
    async with test_session_factory() as session:
        assert await session.scalar(select(func.count()).select_from(PaymentReceipt)) == 1


@pytest.mark.usefixtures("receipt_environment")
async def test_edit_during_image_processing_invalidates_the_receipt_version(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    ad = await create_owned_draft(api_client, test_session_factory, department, province)
    ad_path = f"/api/v1/advertiser/ads/{ad['id']}"
    receipt_path = f"{ad_path}/payment-receipt"
    headers = csrf_headers(api_client)
    run_in_threadpool = receipt_router.run_in_threadpool

    async def edit_first(function: Callable[[str], bytes], image: str) -> bytes:
        edit = await api_client.put(
            ad_path, json=update_payload(ad, department, province), headers=headers
        )
        assert edit.status_code == 200
        return await run_in_threadpool(function, image)

    monkeypatch.setattr(receipt_router, "run_in_threadpool", edit_first)
    response = await api_client.post(
        receipt_path, json=receipt_body(ad["updated_at"]), headers=headers
    )
    assert response.status_code == 409
    assert (await api_client.get(receipt_path)).json()["receipt"] is None


REVIEWS = "/api/v1/payment-reviews"
APPROVAL = {
    "status": "APPROVED",
    "verified_reference": "00000123",
    "verified_payment_date": "2026-01-01",
}


@pytest.fixture
async def reviewer(api_client: AsyncClient) -> AsyncIterator[tuple[AsyncClient, str]]:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        assert (await client.get(REVIEWS)).status_code == 401
        await authenticate(client, ACCOUNT_B)
        me = (await client.get("/api/v1/auth/me")).json()
        assert not me["can_review_payments"]
        app.dependency_overrides[get_settings] = lambda: get_settings().model_copy(
            update={"payment_reviewer_ids": frozenset({uuid.UUID(me["id"])})}
        )
        assert (await client.get("/api/v1/auth/me")).json()["can_review_payments"]
        yield client, me["id"]


async def test_reviewer_has_no_advertiser_permissions(
    test_session_factory: async_sessionmaker[AsyncSession],
    reviewer: tuple[AsyncClient, str],
) -> None:
    client, _ = reviewer
    department, province, _ = await add_locations(test_session_factory)
    assert (await client.get(REVIEWS)).status_code == 200
    for path in (
        "/advertiser/ads",
        "/advertiser/ads/expiration-summary",
        "/advertiser/profile",
        "/advertiser/profile/contacts",
    ):
        assert (await client.get(f"/api/v1{path}")).status_code == 403

    created = await client.post(
        "/api/v1/advertiser/ads",
        json=ad_payload(department, province),
        headers=csrf_headers(client),
    )
    assert created.status_code == 403


async def test_reviewer_rejects_then_approves_a_corrected_receipt(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
    reviewer: tuple[AsyncClient, str],
) -> None:
    review_client, reviewer_id = reviewer
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    ad = await create_owned_draft(api_client, test_session_factory, department, province)
    ad_path = f"/api/v1/advertiser/ads/{ad['id']}"
    public_path = f"/api/v1/ads/{ad['id']}"
    receipt_path = f"{ad_path}/payment-receipt"
    owner_headers = csrf_headers(api_client)
    reviewer_headers = csrf_headers(review_client)

    sent = await api_client.post(
        receipt_path, json=receipt_body(ad["updated_at"]), headers=owner_headers
    )
    assert sent.status_code == 201
    receipt_id = sent.json()["receipt"]["id"]
    review_path = f"{REVIEWS}/{receipt_id}"
    assert (await api_client.get(REVIEWS)).status_code == 403
    assert (await api_client.get(f"{review_path}/receipt")).status_code == 403
    assert (await review_client.get(receipt_path)).status_code == 403
    assert (
        await api_client.post(f"{review_path}/decision", json=APPROVAL, headers=owner_headers)
    ).status_code == 403
    listing = (await review_client.get(REVIEWS)).json()
    assert [item["id"] for item in listing["items"]] == [receipt_id]
    assert listing["items"][0]["amount"] == 5
    image = await review_client.get(f"{review_path}/receipt")
    assert image.headers["cache-control"] == "private, no-store"
    assert image.content.startswith(b"\xff\xd8")
    assert (await api_client.get(public_path)).status_code == 404

    decision_url = f"{review_path}/decision"
    assert (await review_client.post(decision_url, json=APPROVAL)).status_code == 403
    assert (
        await review_client.post(
            decision_url,
            json={**APPROVAL, "verified_reference": "00000124"},
            headers=reviewer_headers,
        )
    ).status_code == 422
    assert (
        await review_client.post(
            decision_url, json={"status": "REJECTED", "reason": "  "}, headers=reviewer_headers
        )
    ).status_code == 422
    reason = "La imagen no permite leer el número de operación."
    rejected = await review_client.post(
        decision_url, json={"status": "REJECTED", "reason": reason}, headers=reviewer_headers
    )
    assert rejected.status_code == 200
    assert rejected.json()["reviewer_id"] == reviewer_id
    assert rejected.json()["decided_at"]
    assert (await api_client.get(public_path)).status_code == 404
    ad = (await api_client.get(ad_path)).json()
    assert ad["payment_status"] == "REJECTED"
    assert ad["payment_in_review"] is False
    assert ad["payment_rejection_reason"] == reason
    assert (await api_client.get(receipt_path)).json()["receipt"]["rejection_reason"] == reason

    corrected = await api_client.post(
        receipt_path, json=receipt_body(ad["updated_at"]), headers=owner_headers
    )
    assert corrected.status_code == 201
    new_id = corrected.json()["receipt"]["id"]
    assert new_id != receipt_id
    assert (await review_client.get(review_path)).json()["rejection_reason"] == reason
    assert (
        await api_client.get(f"{receipt_path}/image", params={"receipt_id": receipt_id})
    ).status_code == 200
    responses = await asyncio.gather(*(
        review_client.post(f"{REVIEWS}/{new_id}/decision", json=APPROVAL, headers=reviewer_headers)
        for _ in range(2)
    ))
    assert sorted(response.status_code for response in responses) == [200, 409]
    published = (await api_client.get(ad_path)).json()
    assert published["status"] == "PUBLIC"
    assert published["payment_status"] == "APPROVED"
    assert published["payment_in_review"] is False
    assert datetime.fromisoformat(published["expires_at"]) - datetime.fromisoformat(
        published["published_at"]
    ) == timedelta(days=15)
    assert (await api_client.get(public_path)).status_code == 200
    assert (await review_client.get(REVIEWS)).json()["total_items"] == 0
    approved = (await review_client.get(REVIEWS, params={"status": "APPROVED"})).json()
    assert [item["id"] for item in approved["items"]] == [new_id]


async def test_same_abono_cannot_publish_two_ads_simultaneously(
    api_client: AsyncClient,
    test_session_factory: async_sessionmaker[AsyncSession],
    reviewer: tuple[AsyncClient, str],
) -> None:
    review_client, _ = reviewer
    department, province, _ = await add_locations(test_session_factory)
    await authenticate(api_client, ACCOUNT_A)
    receipts = []
    paths = []
    for reference in (" BC-010 ", "bc-010"):
        ad = await create_owned_draft(api_client, test_session_factory, department, province)
        ad_path = f"/api/v1/advertiser/ads/{ad['id']}"
        paths.append(ad_path)
        sent = await api_client.post(
            f"{ad_path}/payment-receipt",
            json={**receipt_body(ad["updated_at"]), "operation_reference": reference},
            headers=csrf_headers(api_client),
        )
        assert sent.status_code == 201
        receipts.append(sent.json()["receipt"]["id"])
    decisions = await asyncio.gather(*(
        review_client.post(
            f"{REVIEWS}/{receipt_id}/decision",
            json={**APPROVAL, "verified_reference": "BC-010"},
            headers=csrf_headers(review_client),
        )
        for receipt_id in receipts
    ))
    assert sorted(decision.status_code for decision in decisions) == [200, 409]
    blocked = next(decision for decision in decisions if decision.status_code == 409)
    assert "ya fue usado" in blocked.json()["error"]["message"]
    ads = [(await api_client.get(path)).json() for path in paths]
    assert {ad["status"] for ad in ads} == {"PUBLIC", "DRAFT"}
    pending = next(ad for ad in ads if ad["status"] == "DRAFT")
    assert pending["payment_in_review"]
    assert pending["published_at"] is None
