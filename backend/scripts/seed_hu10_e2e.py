import asyncio
import uuid

from sqlalchemy import select
from sqlalchemy.engine import make_url

from app.ads.models import Ad, AdCategory, AdSource, AdStatus
from app.auth.models import Advertiser
from app.auth.profile_schemas import AdvertiserProfileUpdate
from app.auth.profile_service import AdvertiserProfileService
from app.auth.repository import AdvertiserRepository
from app.auth.security import hash_password
from app.core.config import get_settings
from app.database.session import SessionFactory
from app.locations.models import Department, Province

E2E_EMAIL = "hu10-e2e@example.com"
E2E_PASSWORD = "ClaveE2E2026"
ADVERTISER_ID = uuid.UUID("4566b9ce-9db4-4328-b921-c55c0655aeab")
AD_ID = uuid.UUID("c92ef293-c3e2-49a8-8d8a-8099cbf8ff45")


def require_test_database() -> None:
    database_name = make_url(get_settings().database_url).database or ""
    if not database_name.lower().endswith("_test"):
        raise RuntimeError(
            "Operación cancelada: la fixture HU-10 solo puede usar una base terminada en '_test'."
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
        return await AdvertiserProfileService(AdvertiserRepository(session)).update(
            advertiser.id,
            AdvertiserProfileUpdate(
                profile_name="Negocio E2E inicial",
                profile_phone="+51966123456",
                profile_contact_email="perfil-hu10@example.com",
                expected_updated_at=advertiser.updated_at,
            ),
        )


async def upsert_ad(advertiser_id: uuid.UUID) -> None:
    async with SessionFactory() as session, session.begin():
        department = await session.scalar(
            select(Department).where(Department.name == "Lima")
        )
        if department is None:
            raise RuntimeError("La fixture HU-10 requiere el departamento Lima.")
        province = await session.scalar(
            select(Province).where(
                Province.department_id == department.id,
                Province.name == "Huaral",
            )
        )
        if province is None:
            raise RuntimeError("La fixture HU-10 requiere la provincia Huaral.")

        ad = await session.get(Ad, AD_ID)
        if ad is None:
            ad = Ad(id=AD_ID)
            session.add(ad)
        ad.owner_advertiser_id = advertiser_id
        ad.source = AdSource.ADVERTISER
        ad.status = AdStatus.PUBLIC
        ad.withdrawn_at = None
        ad.category = AdCategory.SERVICIOS
        ad.title = "Anuncio con contacto independiente HU-10"
        ad.description = (
            "Anuncio E2E que conserva sus datos de contacto cuando cambia el perfil."
        )
        ad.department_id = department.id
        ad.province_id = province.id
        ad.contact_name = "Contacto original del anuncio"
        ad.contact_phone = "+51970111222"
        ad.contact_email = "anuncio-hu10@example.com"


async def main() -> None:
    require_test_database()
    advertiser = await upsert_advertiser()
    await upsert_ad(advertiser.id)
    print("Fixture HU-10 E2E preparada de forma idempotente.")


if __name__ == "__main__":
    asyncio.run(main())
