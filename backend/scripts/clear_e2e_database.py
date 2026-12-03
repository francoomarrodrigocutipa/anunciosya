import asyncio

from sqlalchemy import text
from sqlalchemy.engine import make_url

from app.core.config import get_settings
from app.database.session import engine


async def main() -> None:
    database_name = make_url(get_settings().database_url).database or ""
    if not database_name.lower().endswith("_test"):
        raise RuntimeError(
            "Operación cancelada: la limpieza E2E solo puede usar una base terminada en '_test'."
        )

    async with engine.begin() as connection:
        ads_table = await connection.scalar(text("SELECT to_regclass('public.ads')"))
        if ads_table is not None:
            await connection.execute(
                text(
                    "TRUNCATE TABLE simulated_payments, ads, sessions, advertisers, "
                    "provinces, departments RESTART IDENTITY CASCADE"
                )
            )
    await engine.dispose()
    print("Base E2E vaciada explícitamente antes del downgrade seguro.")


if __name__ == "__main__":
    asyncio.run(main())
