import asyncio
import uuid

from sqlalchemy import select
from sqlalchemy.engine import make_url

from app.ads.models import Ad, AdCategory, AdSource, AdStatus
from app.auth.models import Advertiser
from app.auth.security import hash_password
from app.core.config import get_settings
from app.database.session import SessionFactory
from app.locations.models import Department, Province

E2E_EMAIL = "hu08-e2e@example.com"
E2E_PASSWORD = "ClaveE2E2026"
ADVERTISER_ID = uuid.UUID("d49e81e8-f840-44a9-89bf-fd032e57610c")
DRAFT_ID = uuid.UUID("af52df2b-0cae-4e6c-938d-ce3282928cbb")
PUBLIC_ID = uuid.UUID("a35aa82e-ed42-426c-9e52-e05ee89127e5")


def require_test_database() -> None:
    database_name = make_url(get_settings().database_url).database or ""
    if not database_name.lower().endswith("_test"):
        raise RuntimeError(
            "Operación cancelada: la fixture HU-08 solo puede usar una base terminada en '_test'."
        )


async def upsert_advertiser() -> Advertiser:
    async with SessionFactory() as session, session.begin():
        advertiser = await session.scalar(
            select(Advertiser).where(Advertiser.email == E2E_EMAIL)
        )
        if advertiser is None:
            advertiser = Advertiser(
                id=ADVERTISER_ID,
                email=E2E_EMAIL,
                password_hash=hash_password(E2E_PASSWORD),
            )
            session.add(advertiser)
            await session.flush()
        return advertiser


async def upsert_ads(advertiser_id: uuid.UUID) -> None:
    async with SessionFactory() as session, session.begin():
        department = await session.scalar(
            select(Department).where(Department.name == "Lima")
        )
        if department is None:
            raise RuntimeError("La fixture HU-08 requiere el departamento Lima.")
        province = await session.scalar(
            select(Province).where(
                Province.department_id == department.id,
                Province.name == "Huaral",
            )
        )
        if province is None:
            raise RuntimeError("La fixture HU-08 requiere la provincia Huaral.")

        values = (
            (
                DRAFT_ID,
                AdStatus.DRAFT,
                "Borrador E2E editable",
                "Borrador preparado exclusivamente para validar la edición de anuncios.",
            ),
            (
                PUBLIC_ID,
                AdStatus.PUBLIC,
                "Anuncio E2E público no editable",
                "Anuncio público preparado para comprobar que la edición no está disponible.",
            ),
        )
        for ad_id, status, title, description in values:
            ad = await session.get(Ad, ad_id)
            if ad is None:
                ad = Ad(id=ad_id)
                session.add(ad)
            ad.owner_advertiser_id = advertiser_id
            ad.source = AdSource.ADVERTISER
            ad.status = status
            ad.withdrawn_at = None
            ad.category = AdCategory.SERVICIOS
            ad.title = title
            ad.description = description
            ad.department_id = department.id
            ad.province_id = province.id
            ad.contact_name = "Contacto E2E HU-08"
            ad.contact_phone = "+51988123456"
            ad.contact_email = E2E_EMAIL


async def main() -> None:
    require_test_database()
    advertiser = await upsert_advertiser()
    await upsert_ads(advertiser.id)
    print("Fixture HU-08 E2E preparada de forma idempotente.")


if __name__ == "__main__":
    asyncio.run(main())
