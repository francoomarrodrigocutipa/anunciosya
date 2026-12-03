import uuid
from datetime import UTC, datetime, timedelta

from alembic import command
from alembic.config import Config
from sqlalchemy import func, inspect, select, text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from app.ads.models import Ad, AdCategory, SimulatedPayment
from app.ads.repository import AdRepository
from seed.seed_demo import ADS, seed
from tests.conftest import SampleRecords


async def test_migrations_create_tables_constraints_and_indexes(
    clean_database: None,
    test_engine: AsyncEngine,
) -> None:
    async with test_engine.connect() as connection:
        tables = await connection.run_sync(lambda sync: inspect(sync).get_table_names())
        ad_indexes = await connection.run_sync(
            lambda sync: {item["name"] for item in inspect(sync).get_indexes("ads")}
        )
        ad_checks = await connection.run_sync(
            lambda sync: {item["name"] for item in inspect(sync).get_check_constraints("ads")}
        )
        payment_indexes = await connection.run_sync(
            lambda sync: {
                item["name"] for item in inspect(sync).get_indexes("simulated_payments")
            }
        )
        payment_checks = await connection.run_sync(
            lambda sync: {
                item["name"]
                for item in inspect(sync).get_check_constraints("simulated_payments")
            }
        )
        advertiser_columns = await connection.run_sync(
            lambda sync: {
                item["name"] for item in inspect(sync).get_columns("advertisers")
            }
        )
        advertiser_checks = await connection.run_sync(
            lambda sync: {
                item["name"]
                for item in inspect(sync).get_check_constraints("advertisers")
            }
        )
        ad_columns = await connection.run_sync(
            lambda sync: {item["name"] for item in inspect(sync).get_columns("ads")}
        )

    assert {
        "departments",
        "provinces",
        "advertisers",
        "sessions",
        "ads",
        "simulated_payments",
    } <= set(tables)
    assert {
        "ix_ads_owner_created",
        "ix_ads_public_lookup",
        "ix_ads_public_filters",
        "ix_ads_public_expiration",
    } <= ad_indexes
    assert {
        "ck_ads_release1_visibility",
        "ck_ads_title_length",
        "ck_ads_description_length",
        "ck_ads_contact_method_required",
        "ck_ads_expiration_matches_publication",
    } <= ad_checks
    assert {
        "ix_simulated_payments_ad_created",
        "uq_simulated_payments_pending_ad",
        "uq_simulated_payments_confirmed_ad",
    } <= payment_indexes
    assert {
        "ck_simulated_payments_amount_fixed",
        "ck_simulated_payments_currency_fixed",
        "ck_simulated_payments_status_allowed",
        "ck_simulated_payments_decision_time_matches_status",
    } <= payment_checks
    assert "role" in advertiser_columns
    assert "expires_at" in ad_columns
    assert "withdrawn_at" in ad_columns
    assert "ck_advertisers_role_allowed" in advertiser_checks
    assert {
        "ck_ads_retirement_metadata",
        "ck_ads_removal_reason_length",
        "ck_ads_withdrawal_metadata",
    } <= ad_checks


async def test_repositories_isolate_owners_and_public_ads(
    sample_records: SampleRecords,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    async with test_session_factory() as session:
        repository = AdRepository(session)
        owner_a_ads = await repository.list_for_owner(sample_records.advertiser_a_id)
        public_ads = list(await session.scalars(repository.public_query()))

    assert {item.id for item in owner_a_ads} == {
        sample_records.draft_a_id,
        sample_records.public_a_id,
    }
    assert {item.id for item in public_ads} == {
        sample_records.public_a_id,
        sample_records.public_demo_id,
    }


async def test_seed_is_idempotent_and_only_creates_public_demos(
    clean_database: None,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    await seed(test_session_factory)
    await seed(test_session_factory)

    async with test_session_factory() as session:
        ads = list(await session.scalars(select(Ad)))

    assert len(ads) == len(ADS)
    assert len(ADS) == 50
    assert {item.category for item in ads} == set(AdCategory)
    assert all(item.source.value == "DEMO" for item in ads)
    assert all(item.status.value == "PUBLIC" for item in ads)


async def test_hu04_migration_preserves_public_ads_from_0006(
    clean_database: None,
    migrated_database: str,
    test_engine: AsyncEngine,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> None:
    config = Config("alembic.ini")
    config.set_main_option("sqlalchemy.url", migrated_database.replace("%", "%%"))
    advertiser_id = uuid.UUID("2cd12de5-7e1d-40d3-b5ff-068c0a320004")
    department_id = uuid.UUID("0b7cf15e-7828-49bf-9380-3ee477520004")
    province_id = uuid.UUID("6b7a7713-6144-48db-8016-bd40eec20004")
    ad_id = uuid.UUID("9312052b-9548-4c92-98ba-131f607b0004")

    await test_engine.dispose()
    command.downgrade(config, "0006")
    try:
        async with test_engine.begin() as connection:
            await connection.execute(
                text(
                    "INSERT INTO departments (id, code, name) "
                    "VALUES (:id, 'HU04-M', 'Departamento migración')"
                ),
                {"id": department_id},
            )
            await connection.execute(
                text(
                    "INSERT INTO provinces (id, department_id, code, name) "
                    "VALUES (:id, :department_id, 'HU04-M-P', 'Provincia migración')"
                ),
                {"id": province_id, "department_id": department_id},
            )
            await connection.execute(
                text(
                    "INSERT INTO advertisers (id, email, password_hash) "
                    "VALUES (:id, 'hu04-migration@example.com', 'legacy-hash')"
                ),
                {"id": advertiser_id},
            )
            await connection.execute(
                text(
                    "INSERT INTO ads ("
                    "id, owner_advertiser_id, source, status, category, title, "
                    "description, department_id, province_id, contact_name, contact_email"
                    ") VALUES ("
                    ":id, :owner_id, 'ADVERTISER', 'PUBLIC', 'SERVICIOS', "
                    "'Anuncio público anterior HU-04', "
                    "'Descripción histórica que debe conservarse durante la migración.', "
                    ":department_id, :province_id, 'Contacto histórico', "
                    "'historico@example.com')"
                ),
                {
                    "id": ad_id,
                    "owner_id": advertiser_id,
                    "department_id": department_id,
                    "province_id": province_id,
                },
            )
        await test_engine.dispose()
        command.upgrade(config, "head")

        async with test_session_factory() as session:
            ad = await session.get(Ad, ad_id)
            payment_count = await session.scalar(
                select(func.count()).select_from(SimulatedPayment)
            )
        assert ad is not None
        assert ad.status.value == "PUBLIC"
        assert ad.published_at is None
        assert payment_count == 0
    finally:
        await test_engine.dispose()
        command.upgrade(config, "head")


async def test_hu05_migrations_preserve_existing_accounts_ads_and_payments(
    clean_database: None,
    migrated_database: str,
    test_engine: AsyncEngine,
) -> None:
    config = Config("alembic.ini")
    config.set_main_option("sqlalchemy.url", migrated_database.replace("%", "%%"))
    advertiser_id = uuid.UUID("2cd12de5-7e1d-40d3-b5ff-068c0a320005")
    department_id = uuid.UUID("0b7cf15e-7828-49bf-9380-3ee477520005")
    province_id = uuid.UUID("6b7a7713-6144-48db-8016-bd40eec20005")
    ad_id = uuid.UUID("9312052b-9548-4c92-98ba-131f607b0005")
    payment_id = uuid.UUID("8312052b-9548-4c92-98ba-131f607b0005")

    await test_engine.dispose()
    command.downgrade(config, "0007")
    try:
        async with test_engine.begin() as connection:
            await connection.execute(
                text(
                    "INSERT INTO departments (id, code, name) "
                    "VALUES (:id, 'HU05-M', 'Departamento migración HU-05')"
                ),
                {"id": department_id},
            )
            await connection.execute(
                text(
                    "INSERT INTO provinces (id, department_id, code, name) "
                    "VALUES (:id, :department_id, 'HU05-M-P', 'Provincia migración HU-05')"
                ),
                {"id": province_id, "department_id": department_id},
            )
            await connection.execute(
                text(
                    "INSERT INTO advertisers (id, email, password_hash) "
                    "VALUES (:id, 'hu05-migration@example.com', 'legacy-hash')"
                ),
                {"id": advertiser_id},
            )
            await connection.execute(
                text(
                    "INSERT INTO ads ("
                    "id, owner_advertiser_id, source, status, category, title, "
                    "description, department_id, province_id, contact_name, contact_email"
                    ") VALUES ("
                    ":id, :owner_id, 'ADVERTISER', 'PUBLIC', 'SERVICIOS', "
                    "'Anuncio público anterior HU-05', "
                    "'Descripción histórica que debe conservarse durante la migración.', "
                    ":department_id, :province_id, 'Contacto histórico', "
                    "'historico@example.com')"
                ),
                {
                    "id": ad_id,
                    "owner_id": advertiser_id,
                    "department_id": department_id,
                    "province_id": province_id,
                },
            )
            await connection.execute(
                text(
                    "INSERT INTO simulated_payments ("
                    "id, ad_id, advertiser_id, amount, currency, status, ad_updated_at, "
                    "decided_at"
                    ") SELECT :id, id, :advertiser_id, 5.00, 'PEN', 'CONFIRMED', "
                    "updated_at, now() "
                    "FROM ads WHERE id = :ad_id"
                ),
                {
                    "id": payment_id,
                    "advertiser_id": advertiser_id,
                    "ad_id": ad_id,
                },
            )

        await test_engine.dispose()
        command.upgrade(config, "head")

        async with test_engine.connect() as connection:
            account = (
                await connection.execute(
                    text("SELECT role FROM advertisers WHERE id = :id"),
                    {"id": advertiser_id},
                )
            ).one()
            migrated_ad = (
                await connection.execute(
                    text(
                        "SELECT status::text, removal_reason, retired_at, "
                        "retired_by_administrator_id FROM ads WHERE id = :id"
                    ),
                    {"id": ad_id},
                )
            ).one()
            payment_count = await connection.scalar(
                text("SELECT count(*) FROM simulated_payments WHERE id = :id"),
                {"id": payment_id},
            )
            enum_values = set(
                (
                    await connection.execute(
                        text(
                            "SELECT enumlabel FROM pg_enum "
                            "JOIN pg_type ON pg_type.oid = pg_enum.enumtypid "
                            "WHERE pg_type.typname = 'ad_status'"
                        )
                    )
                ).scalars()
            )

        assert account.role == "ADVERTISER"
        assert migrated_ad.status == "PUBLIC"
        assert migrated_ad.removal_reason is None
        assert migrated_ad.retired_at is None
        assert migrated_ad.retired_by_administrator_id is None
        assert payment_count == 1
        assert enum_values == {"DRAFT", "PUBLIC", "WITHDRAWN", "RETIRED"}

        await test_engine.dispose()
        command.downgrade(config, "0008")
        command.upgrade(config, "head")
    finally:
        await test_engine.dispose()
        command.upgrade(config, "head")


async def test_hu07_migration_backfills_only_reliable_publication_dates(
    clean_database: None,
    migrated_database: str,
    test_engine: AsyncEngine,
) -> None:
    config = Config("alembic.ini")
    config.set_main_option("sqlalchemy.url", migrated_database.replace("%", "%%"))
    advertiser_id = uuid.UUID("2cd12de5-7e1d-40d3-b5ff-068c0a320007")
    department_id = uuid.UUID("0b7cf15e-7828-49bf-9380-3ee477520007")
    province_id = uuid.UUID("6b7a7713-6144-48db-8016-bd40eec20007")
    dated_ad_id = uuid.UUID("9312052b-9548-4c92-98ba-131f607b0007")
    legacy_ad_id = uuid.UUID("9312052b-9548-4c92-98ba-131f607b1007")

    await test_engine.dispose()
    command.downgrade(config, "0010")
    try:
        async with test_engine.begin() as connection:
            await connection.execute(
                text(
                    "INSERT INTO departments (id, code, name) "
                    "VALUES (:id, 'HU07-M', 'Departamento migración HU-07')"
                ),
                {"id": department_id},
            )
            await connection.execute(
                text(
                    "INSERT INTO provinces (id, department_id, code, name) "
                    "VALUES (:id, :department_id, 'HU07-M-P', 'Provincia migración HU-07')"
                ),
                {"id": province_id, "department_id": department_id},
            )
            await connection.execute(
                text(
                    "INSERT INTO advertisers (id, email, password_hash) "
                    "VALUES (:id, 'hu07-migration@example.com', 'legacy-hash')"
                ),
                {"id": advertiser_id},
            )
            for ad_id, published_at in (
                (dated_ad_id, datetime(2026, 11, 1, 10, tzinfo=UTC)),
                (legacy_ad_id, None),
            ):
                await connection.execute(
                    text(
                        "INSERT INTO ads ("
                        "id, owner_advertiser_id, source, status, category, title, "
                        "description, department_id, province_id, contact_name, "
                        "contact_email, published_at"
                        ") VALUES ("
                        ":id, :owner_id, 'ADVERTISER', 'PUBLIC', 'SERVICIOS', "
                        "'Anuncio migración HU-07', "
                        "'Descripción histórica válida para probar el vencimiento.', "
                        ":department_id, :province_id, 'Contacto histórico', "
                        "'historico@example.com', :published_at)"
                    ),
                    {
                        "id": ad_id,
                        "owner_id": advertiser_id,
                        "department_id": department_id,
                        "province_id": province_id,
                        "published_at": published_at,
                    },
                )

        await test_engine.dispose()
        command.upgrade(config, "head")

        async with test_engine.connect() as connection:
            rows = {
                row.id: row
                for row in (
                    await connection.execute(
                        text(
                            "SELECT id, published_at, expires_at FROM ads "
                            "WHERE id IN (:dated, :legacy)"
                        ),
                        {"dated": dated_ad_id, "legacy": legacy_ad_id},
                    )
                ).all()
            }

        assert (
            rows[dated_ad_id].expires_at - rows[dated_ad_id].published_at
            == timedelta(days=15)
        )
        assert rows[legacy_ad_id].published_at is None
        assert rows[legacy_ad_id].expires_at is None
    finally:
        await test_engine.dispose()
        command.upgrade(config, "head")
