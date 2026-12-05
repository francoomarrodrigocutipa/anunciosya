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

OWNER_EMAIL = "hu04-owner@example.com"
OTHER_EMAIL = "hu04-other@example.com"
REVIEWER_EMAIL = "hu11-reviewer@example.com"
E2E_PASSWORD = "ClaveE2E2026"
OWNER_ID = uuid.UUID("7f9591e7-9535-4273-91ad-b7088d5a4c04")
OTHER_ID = uuid.UUID("ab609f17-0de2-4cf1-80e0-1fc6c8ba0b04")
REVIEWER_ID = uuid.UUID("73f3989d-dc2c-4ca8-839d-dcdbd0f5e411")
PUBLIC_ID = uuid.UUID("a8b7193a-1f72-4225-86f5-a3135d9a4c04")
DRAFTS = {
    "chromium-desktop": uuid.UUID("413e113d-67d0-4640-942e-f3f8c0ca0401"),
    "chromium-mobile": uuid.UUID("413e113d-67d0-4640-942e-f3f8c0ca0402"),
    "chromium-tablet": uuid.UUID("413e113d-67d0-4640-942e-f3f8c0ca0403"),
}


def require_test_database() -> None:
    database_name = make_url(get_settings().database_url).database or ""
    if not database_name.lower().endswith("_test"):
        raise RuntimeError(
            "Operación cancelada: la fixture HU-04 solo puede usar una base terminada en '_test'."
        )


async def upsert_advertiser(
    advertiser_id: uuid.UUID,
    email: str,
) -> Advertiser:
    async with SessionFactory() as session, session.begin():
        advertiser = await session.scalar(
            select(Advertiser).where(Advertiser.email == email)
        )
        if advertiser is None:
            advertiser = Advertiser(
                id=advertiser_id,
                email=email,
                password_hash=hash_password(E2E_PASSWORD),
            )
            session.add(advertiser)
            await session.flush()
        return advertiser


async def upsert_ads(owner_id: uuid.UUID, other_id: uuid.UUID) -> None:
    async with SessionFactory() as session, session.begin():
        department = await session.scalar(
            select(Department).where(Department.name == "Lima")
        )
        if department is None:
            raise RuntimeError("La fixture HU-04 requiere el departamento Lima.")
        province = await session.scalar(
            select(Province).where(
                Province.department_id == department.id,
                Province.name == "Huaral",
            )
        )
        if province is None:
            raise RuntimeError("La fixture HU-04 requiere la provincia Huaral.")

        values = [
            (
                ad_id,
                owner_id,
                AdStatus.DRAFT,
                f"Borrador publicable HU-04 {project}",
            )
            for project, ad_id in DRAFTS.items()
        ]
        values.extend(
            [
                (
                    PUBLIC_ID,
                    owner_id,
                    AdStatus.PUBLIC,
                    "Anuncio histórico público HU-04",
                ),
                (
                    uuid.UUID("203f652d-2cbf-452e-9815-bd62654a4c04"),
                    other_id,
                    AdStatus.DRAFT,
                    "Borrador protegido de otro anunciante HU-04",
                ),
            ]
        )
        for ad_id, advertiser_id, status, title in values:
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
            ad.description = (
                "Anuncio preparado exclusivamente para validar el pago simulado HU-04."
            )
            ad.department_id = department.id
            ad.province_id = province.id
            ad.contact_name = "Contacto E2E HU-04"
            ad.contact_phone = "+51966123456"
            ad.contact_email = OWNER_EMAIL
            ad.published_at = None


async def main() -> None:
    require_test_database()
    owner = await upsert_advertiser(OWNER_ID, OWNER_EMAIL)
    other = await upsert_advertiser(OTHER_ID, OTHER_EMAIL)
    await upsert_advertiser(REVIEWER_ID, REVIEWER_EMAIL)
    await upsert_ads(owner.id, other.id)
    print("Fixture HU-04 E2E preparada de forma idempotente.")


if __name__ == "__main__":
    asyncio.run(main())
