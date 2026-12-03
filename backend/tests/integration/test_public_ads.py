from datetime import UTC, datetime, timedelta

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.ads.models import Ad, AdStatus
from app.ads.repository import AdRepository
from app.auth.models import AccountRole, Advertiser
from tests.conftest import SampleRecords


async def test_retired_ad_is_absent_from_public_list_and_detail(
    sample_records: SampleRecords,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    async with test_session_factory() as session, session.begin():
        administrator = Advertiser(
            email="public-regression-admin@example.com",
            password_hash="controlled-test-hash",
            role=AccountRole.ADMIN,
        )
        session.add(administrator)
        await session.flush()
        ad = await session.get(Ad, sample_records.public_a_id)
        assert ad is not None
        ad.status = AdStatus.RETIRED
        ad.removal_reason = "Retiro de regresión pública."
        ad.retired_at = datetime.now(UTC)
        ad.retired_by_administrator_id = administrator.id

    async with test_session_factory() as session:
        repository = AdRepository(session)
        listed = list(await session.scalars(repository.public_query()))
        detail = await repository.get_public_record(sample_records.public_a_id)

    assert sample_records.public_a_id not in {item.id for item in listed}
    assert detail is None


async def test_expired_ad_is_absent_but_legacy_and_active_ads_remain_public(
    sample_records: SampleRecords,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    now = datetime.now(UTC)
    async with test_session_factory() as session, session.begin():
        expired = await session.get(Ad, sample_records.public_a_id)
        assert expired is not None
        expired.published_at = now - timedelta(days=16)
        expired.expires_at = expired.published_at + timedelta(days=15)

    async with test_session_factory() as session:
        repository = AdRepository(session)
        listed = list(await session.scalars(repository.public_query()))
        detail = await repository.get_public_record(sample_records.public_a_id)

    listed_ids = {item.id for item in listed}
    assert sample_records.public_a_id not in listed_ids
    assert sample_records.public_demo_id in listed_ids
    assert detail is None


async def test_ad_is_not_public_at_exact_database_expiration_boundary(
    sample_records: SampleRecords,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    async with test_session_factory() as session, session.begin():
        await session.execute(
            text(
                "UPDATE ads SET "
                "published_at = statement_timestamp() - INTERVAL '360 hours', "
                "expires_at = statement_timestamp() "
                "WHERE id = :ad_id"
            ),
            {"ad_id": sample_records.public_a_id},
        )

    async with test_session_factory() as session:
        repository = AdRepository(session)
        listed = list(await session.scalars(repository.public_query()))
        detail = await repository.get_public_record(sample_records.public_a_id)

    assert sample_records.public_a_id not in {item.id for item in listed}
    assert detail is None
