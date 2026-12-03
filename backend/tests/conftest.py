import uuid
from collections.abc import AsyncIterator, Iterator
from dataclasses import dataclass

import pytest
import pytest_asyncio
from alembic import command
from alembic.config import Config
from httpx import ASGITransport, AsyncClient
from sqlalchemy import create_engine, text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.ads.models import Ad, AdCategory, AdSource, AdStatus
from app.auth.models import AccountRole, Advertiser
from app.auth.security import hash_password
from app.core.config import get_settings
from app.database.session import get_session
from app.locations.models import Department, Province
from app.main import app


@dataclass(frozen=True)
class SampleRecords:
    advertiser_a_id: uuid.UUID
    advertiser_b_id: uuid.UUID
    department_id: uuid.UUID
    province_id: uuid.UUID
    draft_a_id: uuid.UUID
    draft_b_id: uuid.UUID
    public_a_id: uuid.UUID
    public_demo_id: uuid.UUID


@dataclass(frozen=True)
class FixtureAccount:
    id: uuid.UUID
    email: str
    password: str
    role: AccountRole


def require_test_database_url() -> str:
    test_database_url = get_settings().test_database_url
    if not test_database_url:
        pytest.skip("ANUNCIOSYA_TEST_DATABASE_URL no está configurada.")
    database_name = test_database_url.rsplit("/", maxsplit=1)[-1].split("?", maxsplit=1)[0]
    if not database_name.endswith("_test"):
        pytest.fail("La base de pruebas debe terminar en '_test' para evitar pérdida de datos.")
    return test_database_url


@pytest.fixture(scope="session")
def migrated_database() -> Iterator[str]:
    test_database_url = require_test_database_url()
    alembic_config = Config("alembic.ini")
    alembic_config.set_main_option("sqlalchemy.url", test_database_url.replace("%", "%%"))
    sync_url = test_database_url.replace(
        "postgresql+asyncpg://",
        "postgresql+psycopg://",
    )
    sync_engine = create_engine(sync_url)
    try:
        with sync_engine.begin() as connection:
            if connection.scalar(text("SELECT to_regclass('public.ads')")) is not None:
                connection.execute(
                    text(
                        "TRUNCATE TABLE simulated_payments, ads, sessions, advertisers, "
                        "provinces, departments RESTART IDENTITY CASCADE"
                    )
                )
    finally:
        sync_engine.dispose()
    command.downgrade(alembic_config, "base")
    command.upgrade(alembic_config, "head")
    yield test_database_url


@pytest.fixture
def test_engine(migrated_database: str) -> Iterator[AsyncEngine]:
    engine = create_async_engine(migrated_database, pool_pre_ping=True)
    yield engine


@pytest.fixture
def test_session_factory(
    test_engine: AsyncEngine,
) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(test_engine, expire_on_commit=False)


@pytest_asyncio.fixture
async def clean_database(
    test_engine: AsyncEngine,
) -> AsyncIterator[None]:
    async with test_engine.begin() as connection:
        await connection.execute(
            text(
                "TRUNCATE TABLE simulated_payments, ads, sessions, advertisers, "
                "provinces, departments RESTART IDENTITY CASCADE"
            )
        )
    yield
    await test_engine.dispose()


@pytest_asyncio.fixture
async def api_client(
    clean_database: None,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> AsyncIterator[AsyncClient]:
    async def override_session() -> AsyncIterator[AsyncSession]:
        async with test_session_factory() as session:
            try:
                yield session
            except Exception:
                await session.rollback()
                raise

    app.dependency_overrides[get_session] = override_session
    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as client:
            yield client
    finally:
        app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def administrator_account(
    clean_database: None,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> FixtureAccount:
    password = "ClaveAdmin123"
    account = Advertiser(
        email="fixture-admin@example.com",
        password_hash=hash_password(password),
        role=AccountRole.ADMIN,
    )
    async with test_session_factory() as session, session.begin():
        session.add(account)
        await session.flush()
    return FixtureAccount(
        id=account.id,
        email=account.email,
        password=password,
        role=AccountRole.ADMIN,
    )


@pytest_asyncio.fixture
async def advertiser_account(
    clean_database: None,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> FixtureAccount:
    password = "ClaveAdvertiser123"
    account = Advertiser(
        email="fixture-advertiser@example.com",
        password_hash=hash_password(password),
    )
    async with test_session_factory() as session, session.begin():
        session.add(account)
        await session.flush()
    return FixtureAccount(
        id=account.id,
        email=account.email,
        password=password,
        role=AccountRole.ADVERTISER,
    )


@pytest_asyncio.fixture
async def sample_records(
    clean_database: None,
    test_session_factory: async_sessionmaker[AsyncSession],
) -> SampleRecords:
    department = Department(code="TEST", name="Departamento de prueba")
    province = Province(
        department_id=department.id,
        code="TEST-P",
        name="Provincia de prueba",
    )
    advertiser_a = Advertiser(
        email="advertiser-a@example.com",
        password_hash="fixture-hash-a",
    )
    advertiser_b = Advertiser(
        email="advertiser-b@example.com",
        password_hash="fixture-hash-b",
    )

    async with test_session_factory() as session, session.begin():
        session.add_all([department, advertiser_a, advertiser_b])
        await session.flush()
        province.department_id = department.id
        session.add(province)
        await session.flush()

        draft_a = Ad(
            owner_advertiser_id=advertiser_a.id,
            source=AdSource.ADVERTISER,
            status=AdStatus.DRAFT,
            category=AdCategory.LABORAL,
            title="Borrador anunciante A",
            description="Descripción válida para el borrador privado del anunciante A.",
            department_id=department.id,
            province_id=province.id,
            contact_name="Contacto A",
            contact_email="contact-a@example.invalid",
        )
        draft_b = Ad(
            owner_advertiser_id=advertiser_b.id,
            source=AdSource.ADVERTISER,
            status=AdStatus.DRAFT,
            category=AdCategory.COMERCIAL,
            title="Borrador anunciante B",
            description="Descripción válida para el borrador privado del anunciante B.",
            department_id=department.id,
            province_id=province.id,
            contact_name="Contacto B",
            contact_phone="+51 000 000 020",
        )
        public_a = Ad(
            owner_advertiser_id=advertiser_a.id,
            source=AdSource.ADVERTISER,
            status=AdStatus.PUBLIC,
            category=AdCategory.INMUEBLES,
            title="Anuncio público anunciante A",
            description="Descripción válida para el anuncio público del anunciante A.",
            department_id=department.id,
            province_id=province.id,
            contact_name="Contacto público A",
            contact_email="public-a@example.invalid",
        )
        public_demo = Ad(
            source=AdSource.DEMO,
            status=AdStatus.PUBLIC,
            category=AdCategory.SERVICIOS,
            title="Anuncio público demo",
            description="Descripción válida para un anuncio público de demostración.",
            department_id=department.id,
            province_id=province.id,
            contact_name="Contacto demo",
            contact_email="demo@example.invalid",
        )
        session.add_all([draft_a, draft_b, public_a, public_demo])
        await session.flush()

    return SampleRecords(
        advertiser_a_id=advertiser_a.id,
        advertiser_b_id=advertiser_b.id,
        department_id=department.id,
        province_id=province.id,
        draft_a_id=draft_a.id,
        draft_b_id=draft_b.id,
        public_a_id=public_a.id,
        public_demo_id=public_demo.id,
    )
