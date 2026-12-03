from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.ads.repository import AdRepository
from tests.conftest import SampleRecords


async def test_public_detail_repository_applies_visibility_before_loading_data(
    sample_records: SampleRecords,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    async with test_session_factory() as session:
        repository = AdRepository(session)
        public = await repository.get_public_record(sample_records.public_demo_id)
        draft = await repository.get_public_record(sample_records.draft_a_id)

    assert public is not None
    assert public.ad.id == sample_records.public_demo_id
    assert draft is None
