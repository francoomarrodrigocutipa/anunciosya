from datetime import UTC, datetime

import pytest
from sqlalchemy import inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from app.ads.models import Ad, AdStatus
from tests.conftest import SampleRecords


async def test_withdrawal_migration_creates_column_and_constraint(
    clean_database: None,
    test_engine: AsyncEngine,
) -> None:
    async with test_engine.connect() as connection:
        columns = await connection.run_sync(
            lambda sync: {item["name"] for item in inspect(sync).get_columns("ads")}
        )
        checks = await connection.run_sync(
            lambda sync: {
                item["name"] for item in inspect(sync).get_check_constraints("ads")
            }
        )

    assert "withdrawn_at" in columns
    assert "ck_ads_withdrawal_metadata" in checks


async def test_database_requires_withdrawal_timestamp_only_for_withdrawn_status(
    sample_records: SampleRecords,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    async with test_session_factory() as session:
        ad = await session.get(Ad, sample_records.draft_a_id)
        assert ad is not None
        ad.status = AdStatus.WITHDRAWN
        with pytest.raises(IntegrityError):
            await session.flush()
        await session.rollback()

    async with test_session_factory() as session:
        ad = await session.get(Ad, sample_records.draft_a_id)
        assert ad is not None
        ad.withdrawn_at = datetime.now(UTC)
        with pytest.raises(IntegrityError):
            await session.flush()
        await session.rollback()
