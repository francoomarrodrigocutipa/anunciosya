import asyncio
import uuid

from sqlalchemy import select
from sqlalchemy.engine import make_url

from app.ads.models import Ad, AdCategory, AdSource, AdStatus
from app.auth.models import AccountRole, Advertiser
from app.auth.security import hash_password
from app.core.config import get_settings
from app.database.session import SessionFactory
from app.locations.models import Department, Province

ADMIN_EMAIL = "hu05-admin@example.com"
OWNER_EMAIL = "hu05-owner@example.com"
E2E_PASSWORD = "ClaveE2E2026"
ADMIN_ID = uuid.UUID("ca054475-6c04-4dc0-9560-926d9dfa0501")
OWNER_ID = uuid.UUID("ca054475-6c04-4dc0-9560-926d9dfa0502")
ADS = {
    "chromium-desktop": uuid.UUID("ca054475-6c04-4dc0-9560-926d9dfa0511"),
    "chromium-mobile": uuid.UUID("ca054475-6c04-4dc0-9560-926d9dfa0512"),
    "chromium-tablet": uuid.UUID("ca054475-6c04-4dc0-9560-926d9dfa0513"),
}


def require_test_database() -> None:
    database_name = make_url(get_settings().database_url).database or ""
    if not database_name.lower().endswith("_test"):
        raise RuntimeError(
            "Operación cancelada: la fixture HU-05 solo puede usar una base terminada en '_test'."
        )


async def upsert_account(
    account_id: uuid.UUID,
    email: str,
    role: AccountRole,
) -> Advertiser:
    async with SessionFactory() as session, session.begin():
        account = await session.scalar(
            select(Advertiser).where(Advertiser.email == email)
        )
        if account is None:
            account = Advertiser(
                id=account_id,
                email=email,
                password_hash=hash_password(E2E_PASSWORD),
            )
            session.add(account)
            await session.flush()
        account.role = role
        return account


async def upsert_ads(owner_id: uuid.UUID) -> None:
    async with SessionFactory() as session, session.begin():
        department = await session.scalar(
            select(Department).where(Department.name == "Lima")
        )
        if department is None:
            raise RuntimeError("La fixture HU-05 requiere el departamento Lima.")
        province = await session.scalar(
            select(Province).where(
                Province.department_id == department.id,
                Province.name == "Huaral",
            )
        )
        if province is None:
            raise RuntimeError("La fixture HU-05 requiere la provincia Huaral.")

        for project, ad_id in ADS.items():
            ad = await session.get(Ad, ad_id)
            if ad is None:
                ad = Ad(id=ad_id)
                session.add(ad)
            ad.owner_advertiser_id = owner_id
            ad.source = AdSource.ADVERTISER
            ad.status = AdStatus.PUBLIC
            ad.withdrawn_at = None
            ad.category = AdCategory.SERVICIOS
            ad.title = f"Anuncio moderable HU-05 {project}"
            ad.description = (
                "Contenido público preparado exclusivamente para validar el retiro "
                "administrativo de HU-05."
            )
            ad.department_id = department.id
            ad.province_id = province.id
            ad.contact_name = "Contacto E2E HU-05"
            ad.contact_phone = "+51966123456"
            ad.contact_email = OWNER_EMAIL
            ad.removal_reason = None
            ad.retired_at = None
            ad.retired_by_administrator_id = None


async def main() -> None:
    require_test_database()
    await upsert_account(ADMIN_ID, ADMIN_EMAIL, AccountRole.ADMIN)
    owner = await upsert_account(OWNER_ID, OWNER_EMAIL, AccountRole.ADVERTISER)
    await upsert_ads(owner.id)
    print("Fixture HU-05 E2E preparada de forma idempotente y limitada a la base _test.")


if __name__ == "__main__":
    asyncio.run(main())
