import asyncio

from app.database.session import SessionFactory
from seed.seed_demo import seed_locations


async def seed() -> None:
    async with SessionFactory() as session, session.begin():
        await seed_locations(session)


if __name__ == "__main__":
    asyncio.run(seed())
