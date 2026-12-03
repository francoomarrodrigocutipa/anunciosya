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

E2E_EMAIL = "hu09-e2e@example.com"
E2E_PASSWORD = "ClaveE2E2026"
ADVERTISER_ID = uuid.UUID("82a4aa9e-1c67-41e6-a3d9-1733d14b9c27")
PUBLIC_ID = uuid.UUID("b018a24e-a25e-4a61-a031-7905638c08fb")
DRAFTS = {
    "chromium-desktop": uuid.UUID("757aa515-5b0e-4e13-82da-ac15c1429d5d"),
    "chromium-mobile": uuid.UUID("dd6206ef-56f9-44b6-9317-9e29bdeaf454"),
    "chromium-tablet": uuid.UUID("95761794-bbe5-4c4e-8726-3534c1f7ec99"),
}


def require_test_database() -> None:
    database_name = make_url(get_settings().database_url).database or ""
    if not database_name.lower().endswith("_test"):
        raise RuntimeError(
            "Operación cancelada: la fixture HU-09 solo puede usar una base terminada en '_test'."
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
            raise RuntimeError("La fixture HU-09 requiere el departamento Lima.")
        province = await session.scalar(
            select(Province).where(
                Province.department_id == department.id,
                Province.name == "Huaral",
            )
        )
        if province is None:
            raise RuntimeError("La fixture HU-09 requiere la provincia Huaral.")

        values = [
            (
                ad_id,
                AdStatus.DRAFT,
                f"Borrador eliminable HU-09 {project}",
                "Borrador aislado para validar la eliminación confirmada en E2E.",
            )
            for project, ad_id in DRAFTS.items()
        ]
        values.append(
            (
                PUBLIC_ID,
                AdStatus.PUBLIC,
                "Anuncio público HU-09 protegido",
                "Anuncio público que no debe ofrecer ni aceptar eliminación.",
            )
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
            ad.contact_name = "Contacto E2E HU-09"
            ad.contact_phone = "+51977123456"
            ad.contact_email = E2E_EMAIL


async def main() -> None:
    require_test_database()
    advertiser = await upsert_advertiser()
    await upsert_ads(advertiser.id)
    print("Fixture HU-09 E2E preparada de forma idempotente.")


if __name__ == "__main__":
    asyncio.run(main())
