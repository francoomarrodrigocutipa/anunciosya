import uuid
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import Select, func, or_, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.ads.models import (
    Ad,
    AdCategory,
    AdSource,
    AdStatus,
    PaymentStatus,
    SimulatedPayment,
)
from app.auth.models import Advertiser
from app.locations.models import Department, Province


@dataclass(frozen=True)
class PrivateAdRecord:
    ad: Ad
    department_name: str
    province_name: str
    as_of: datetime


@dataclass(frozen=True)
class ExpirationSummary:
    active: int
    expiring_soon: int
    expired: int


@dataclass(frozen=True)
class PublicAdRecord:
    ad: Ad
    department_name: str
    province_name: str


@dataclass(frozen=True)
class AdminAdRecord:
    ad: Ad
    department_name: str
    province_name: str
    owner_id: uuid.UUID | None
    owner_email: str | None


class AdRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def add(self, ad: Ad) -> Ad:
        self.session.add(ad)
        await self.session.flush()
        return ad

    async def add_payment(self, payment: SimulatedPayment) -> SimulatedPayment:
        self.session.add(payment)
        await self.session.flush()
        return payment

    async def current_time(self) -> datetime:
        value = await self.session.scalar(select(func.statement_timestamp()))
        if value is None:
            raise RuntimeError("PostgreSQL no devolvió un instante de referencia.")
        return value

    def _private_query(self) -> Select[tuple[Ad, str, str, datetime]]:
        return (
            select(Ad, Department.name, Province.name, func.statement_timestamp())
            .join(Department, Department.id == Ad.department_id)
            .join(Province, Province.id == Ad.province_id)
        )

    async def list_for_owner(self, advertiser_id: uuid.UUID) -> list[Ad]:
        result = await self.session.scalars(
            select(Ad)
            .where(
                Ad.source == AdSource.ADVERTISER,
                Ad.owner_advertiser_id == advertiser_id,
            )
            .order_by(Ad.created_at.desc(), Ad.id.desc())
        )
        return list(result)

    async def list_page_for_owner(
        self,
        advertiser_id: uuid.UUID,
        page: int,
        page_size: int,
    ) -> tuple[list[PrivateAdRecord], int]:
        conditions = (
            Ad.source == AdSource.ADVERTISER,
            Ad.owner_advertiser_id == advertiser_id,
        )
        total = await self.session.scalar(
            select(func.count()).select_from(Ad).where(*conditions)
        )
        result = await self.session.execute(
            self._private_query()
            .where(
                *conditions,
            )
            .order_by(Ad.created_at.desc(), Ad.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        records = [
            PrivateAdRecord(
                ad=row[0],
                department_name=row[1],
                province_name=row[2],
                as_of=row[3],
            )
            for row in result.all()
        ]
        return records, int(total or 0)

    async def get_for_owner(
        self,
        ad_id: uuid.UUID,
        advertiser_id: uuid.UUID,
    ) -> PrivateAdRecord | None:
        result = await self.session.execute(
            self._private_query().where(
                Ad.id == ad_id,
                Ad.source == AdSource.ADVERTISER,
                Ad.owner_advertiser_id == advertiser_id,
            )
        )
        row = result.one_or_none()
        if row is None:
            return None
        return PrivateAdRecord(
            ad=row[0],
            department_name=row[1],
            province_name=row[2],
            as_of=row[3],
        )

    async def expiration_summary(self, advertiser_id: uuid.UUID) -> ExpirationSummary:
        now = func.statement_timestamp()
        base_conditions = (
            Ad.source == AdSource.ADVERTISER,
            Ad.owner_advertiser_id == advertiser_id,
            Ad.status == AdStatus.PUBLIC,
            Ad.expires_at.is_not(None),
        )
        row = (
            await self.session.execute(
                select(
                    func.count().filter(Ad.expires_at > now + text("INTERVAL '72 hours'")),
                    func.count().filter(
                        (Ad.expires_at > now)
                        & (Ad.expires_at <= now + text("INTERVAL '72 hours'"))
                    ),
                    func.count().filter(Ad.expires_at <= now),
                ).where(*base_conditions)
            )
        ).one()
        return ExpirationSummary(
            active=int(row[0] or 0),
            expiring_soon=int(row[1] or 0),
            expired=int(row[2] or 0),
        )

    async def get_for_owner_for_update(
        self,
        ad_id: uuid.UUID,
        advertiser_id: uuid.UUID,
    ) -> Ad | None:
        result = await self.session.execute(
            select(Ad)
            .where(
                Ad.id == ad_id,
                Ad.source == AdSource.ADVERTISER,
                Ad.owner_advertiser_id == advertiser_id,
            )
            .with_for_update(of=Ad)
        )
        return result.scalar_one_or_none()

    async def get_for_update(self, ad_id: uuid.UUID) -> Ad | None:
        result = await self.session.execute(
            select(Ad).where(Ad.id == ad_id).with_for_update(of=Ad)
        )
        return result.scalar_one_or_none()

    async def get_pending_payment_for_update(
        self,
        ad_id: uuid.UUID,
    ) -> SimulatedPayment | None:
        result = await self.session.execute(
            select(SimulatedPayment)
            .where(
                SimulatedPayment.ad_id == ad_id,
                SimulatedPayment.status == PaymentStatus.PENDING,
            )
            .with_for_update(of=SimulatedPayment)
        )
        return result.scalar_one_or_none()

    async def get_payment_for_update(
        self,
        payment_id: uuid.UUID,
        ad_id: uuid.UUID,
        advertiser_id: uuid.UUID,
    ) -> SimulatedPayment | None:
        result = await self.session.execute(
            select(SimulatedPayment)
            .where(
                SimulatedPayment.id == payment_id,
                SimulatedPayment.ad_id == ad_id,
                SimulatedPayment.advertiser_id == advertiser_id,
            )
            .with_for_update(of=SimulatedPayment)
        )
        return result.scalar_one_or_none()

    async def delete(self, ad: Ad) -> None:
        await self.session.delete(ad)

    async def flush(self) -> None:
        await self.session.flush()

    def public_query(
        self,
        department_id: uuid.UUID | None = None,
        province_id: uuid.UUID | None = None,
        category: AdCategory | None = None,
    ) -> Select[tuple[Ad]]:
        query = select(Ad).where(*self._public_visibility())
        if department_id is not None:
            query = query.where(Ad.department_id == department_id)
        if province_id is not None:
            query = query.where(Ad.province_id == province_id)
        if category is not None:
            query = query.where(Ad.category == category)
        return query.order_by(Ad.created_at.desc(), Ad.id.desc())

    def _public_record_query(self) -> Select[tuple[Ad, str, str]]:
        return (
            select(Ad, Department.name, Province.name)
            .join(Department, Department.id == Ad.department_id)
            .join(Province, Province.id == Ad.province_id)
            .where(*self._public_visibility())
        )

    @staticmethod
    def _public_visibility() -> tuple[object, ...]:
        return (
            Ad.status == AdStatus.PUBLIC,
            or_(
                Ad.expires_at.is_(None),
                Ad.expires_at > func.statement_timestamp(),
            ),
        )

    async def search_public(
        self,
        *,
        department_id: uuid.UUID | None,
        province_id: uuid.UUID | None,
        category: AdCategory | None,
        page: int,
        page_size: int,
    ) -> tuple[list[PublicAdRecord], int]:
        conditions = []
        if department_id is not None:
            conditions.append(Ad.department_id == department_id)
        if province_id is not None:
            conditions.append(Ad.province_id == province_id)
        if category is not None:
            conditions.append(Ad.category == category)

        visibility = self._public_visibility()
        total = await self.session.scalar(
            select(func.count())
            .select_from(Ad)
            .where(*visibility, *conditions)
        )
        result = await self.session.execute(
            self._public_record_query()
            .where(*conditions)
            .order_by(Ad.created_at.desc(), Ad.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        records = [
            PublicAdRecord(
                ad=row[0],
                department_name=row[1],
                province_name=row[2],
            )
            for row in result.all()
        ]
        return records, int(total or 0)

    async def get_public(self, ad_id: uuid.UUID) -> Ad | None:
        result = await self.session.execute(
            select(Ad).where(
                Ad.id == ad_id,
                *self._public_visibility(),
            )
        )
        return result.scalar_one_or_none()

    async def get_public_record(self, ad_id: uuid.UUID) -> PublicAdRecord | None:
        result = await self.session.execute(
            self._public_record_query().where(Ad.id == ad_id)
        )
        row = result.one_or_none()
        if row is None:
            return None
        return PublicAdRecord(
            ad=row[0],
            department_name=row[1],
            province_name=row[2],
        )

    def _admin_query(self) -> Select[tuple[Ad, str, str, uuid.UUID | None, str | None]]:
        return (
            select(
                Ad,
                Department.name,
                Province.name,
                Advertiser.id,
                Advertiser.email,
            )
            .join(Department, Department.id == Ad.department_id)
            .join(Province, Province.id == Ad.province_id)
            .outerjoin(Advertiser, Advertiser.id == Ad.owner_advertiser_id)
        )

    @staticmethod
    def _admin_record(row: tuple[Ad, str, str, uuid.UUID | None, str | None]) -> AdminAdRecord:
        return AdminAdRecord(
            ad=row[0],
            department_name=row[1],
            province_name=row[2],
            owner_id=row[3],
            owner_email=row[4],
        )

    async def search_admin(
        self,
        *,
        query_text: str | None,
        ad_status: AdStatus | None,
        source: AdSource | None,
        category: AdCategory | None,
        department_id: uuid.UUID | None,
        province_id: uuid.UUID | None,
        page: int,
        page_size: int,
    ) -> tuple[list[AdminAdRecord], int]:
        conditions = []
        if query_text:
            escaped = (
                query_text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
            )
            pattern = f"%{escaped}%"
            conditions.append(
                or_(
                    Ad.title.ilike(pattern, escape="\\"),
                    Ad.description.ilike(pattern, escape="\\"),
                )
            )
        if ad_status is not None:
            conditions.append(Ad.status == ad_status)
        if source is not None:
            conditions.append(Ad.source == source)
        if category is not None:
            conditions.append(Ad.category == category)
        if department_id is not None:
            conditions.append(Ad.department_id == department_id)
        if province_id is not None:
            conditions.append(Ad.province_id == province_id)

        total = await self.session.scalar(
            select(func.count()).select_from(Ad).where(*conditions)
        )
        result = await self.session.execute(
            self._admin_query()
            .where(*conditions)
            .order_by(Ad.created_at.desc(), Ad.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        return (
            [self._admin_record(row) for row in result.all()],
            int(total or 0),
        )

    async def get_admin_record(self, ad_id: uuid.UUID) -> AdminAdRecord | None:
        result = await self.session.execute(
            self._admin_query().where(Ad.id == ad_id)
        )
        row = result.one_or_none()
        return self._admin_record(row) if row is not None else None
