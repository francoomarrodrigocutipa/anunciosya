from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from app.ads.models import Ad
from tests.conftest import SampleRecords


async def test_expiration_migration_creates_column_constraint_and_partial_index(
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
        indexes = await connection.run_sync(
            lambda sync: {item["name"] for item in inspect(sync).get_indexes("ads")}
        )

    assert "expires_at" in columns
    assert "ck_ads_expiration_matches_publication" in checks
    assert "ix_ads_public_expiration" in indexes


async def test_database_rejects_expiration_other_than_exactly_360_hours(
    sample_records: SampleRecords,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    async with test_session_factory() as session:
        ad = await session.get(Ad, sample_records.public_a_id)
        assert ad is not None
        ad.published_at = datetime.now(UTC)
        ad.expires_at = ad.published_at + timedelta(days=14)

        with pytest.raises(IntegrityError):
            await session.flush()
        await session.rollback()
