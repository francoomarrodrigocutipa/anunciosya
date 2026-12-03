import asyncio
import uuid
from datetime import timedelta

from sqlalchemy import func, select
from sqlalchemy.engine import make_url

from app.ads.models import Ad, AdCategory, AdSource, AdStatus
from app.auth.models import Advertiser
from app.auth.security import hash_password
from app.core.config import get_settings
from app.database.session import SessionFactory
from app.locations.models import Department, Province

OWNER_EMAIL = "hu07-owner@example.com"
E2E_PASSWORD = "ClaveE2E2026"
OWNER_ID = uuid.UUID("ca074475-6c04-4dc0-9560-926d9dfa0701")
ADS = {
    "chromium-desktop": {
        "active": uuid.UUID("ca074475-6c04-4dc0-9560-926d9dfa0711"),
        "soon": uuid.UUID("ca074475-6c04-4dc0-9560-926d9dfa0712"),
        "expired": uuid.UUID("ca074475-6c04-4dc0-9560-926d9dfa0713"),
        "management_active": uuid.UUID("ca074475-6c04-4dc0-9560-926d9dfa0714"),
        "management_expired": uuid.UUID("ca074475-6c04-4dc0-9560-926d9dfa0715"),
    },
    "chromium-mobile": {
        "active": uuid.UUID("ca074475-6c04-4dc0-9560-926d9dfa0721"),
        "soon": uuid.UUID("ca074475-6c04-4dc0-9560-926d9dfa0722"),
        "expired": uuid.UUID("ca074475-6c04-4dc0-9560-926d9dfa0723"),
        "management_active": uuid.UUID("ca074475-6c04-4dc0-9560-926d9dfa0724"),
        "management_expired": uuid.UUID("ca074475-6c04-4dc0-9560-926d9dfa0725"),
    },
    "chromium-tablet": {
        "active": uuid.UUID("ca074475-6c04-4dc0-9560-926d9dfa0731"),
        "soon": uuid.UUID("ca074475-6c04-4dc0-9560-926d9dfa0732"),
        "expired": uuid.UUID("ca074475-6c04-4dc0-9560-926d9dfa0733"),
        "management_active": uuid.UUID("ca074475-6c04-4dc0-9560-926d9dfa0734"),
        "management_expired": uuid.UUID("ca074475-6c04-4dc0-9560-926d9dfa0735"),
    },
}


def require_test_database() -> None:
    database_name = make_url(get_settings().database_url).database or ""
    if not database_name.lower().endswith("_test"):
        raise RuntimeError(
            "Operación cancelada: la fixture HU-07 solo puede usar una base terminada en '_test'."
        )


async def main() -> None:
    require_test_database()
    async with SessionFactory() as session, session.begin():
        owner = await session.scalar(
            select(Advertiser).where(Advertiser.email == OWNER_EMAIL)
        )
        if owner is None:
            owner = Advertiser(
                id=OWNER_ID,
                email=OWNER_EMAIL,
                password_hash=hash_password(E2E_PASSWORD),
            )
            session.add(owner)
            await session.flush()

        department = await session.scalar(
            select(Department).where(Department.name == "Lima")
        )
        if department is None:
            raise RuntimeError("La fixture HU-07 requiere el departamento Lima.")
        province = await session.scalar(
            select(Province).where(
                Province.department_id == department.id,
                Province.name == "Huaral",
            )
        )
        if province is None:
            raise RuntimeError("La fixture HU-07 requiere la provincia Huaral.")

        now = await session.scalar(select(func.statement_timestamp()))
        if now is None:
            raise RuntimeError("PostgreSQL no devolvió un instante para la fixture HU-07.")
        offsets = {
            "active": timedelta(days=10),
            "soon": timedelta(days=3),
            "expired": timedelta(days=-1),
            "management_active": timedelta(days=10),
            "management_expired": timedelta(days=-1),
        }
        labels = {
            "active": "activo",
            "soon": "próximo a vencer",
            "expired": "vencido",
            "management_active": "gestionable publicado",
            "management_expired": "gestionable vencido",
        }
        for project, project_ads in ADS.items():
            for kind, ad_id in project_ads.items():
                expires_at = now + offsets[kind]
                ad = await session.get(Ad, ad_id)
                if ad is None:
                    ad = Ad(id=ad_id)
                    session.add(ad)
                ad.owner_advertiser_id = owner.id
                ad.source = AdSource.ADVERTISER
                ad.status = AdStatus.PUBLIC
                ad.withdrawn_at = None
                ad.category = AdCategory.SERVICIOS
                ad.title = f"Anuncio {labels[kind]} HU-07 {project}"
                ad.description = (
                    "Publicación preparada exclusivamente para validar el vencimiento "
                    "automático de HU-07."
                )
                ad.department_id = department.id
                ad.province_id = province.id
                ad.contact_name = "Contacto E2E HU-07"
                ad.contact_phone = "+51967123456"
                ad.contact_email = OWNER_EMAIL
                ad.published_at = expires_at - timedelta(days=15)
                ad.expires_at = expires_at
                ad.removal_reason = None
                ad.retired_at = None
                ad.retired_by_administrator_id = None

    print("Fixture HU-07 E2E preparada de forma idempotente y limitada a la base _test.")


if __name__ == "__main__":
    asyncio.run(main())
