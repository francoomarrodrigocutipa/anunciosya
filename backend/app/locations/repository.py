import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.locations.models import Department, Province


class LocationRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_departments(self) -> list[Department]:
        result = await self.session.scalars(select(Department).order_by(Department.name))
        return list(result)

    async def get_department(self, department_id: uuid.UUID) -> Department | None:
        return await self.session.get(Department, department_id)

    async def list_provinces(self, department_id: uuid.UUID) -> list[Province]:
        result = await self.session.scalars(
            select(Province)
            .where(Province.department_id == department_id)
            .order_by(Province.name)
        )
        return list(result)

    async def get_province_for_department(
        self,
        province_id: uuid.UUID,
        department_id: uuid.UUID,
    ) -> Province | None:
        result = await self.session.execute(
            select(Province).where(
                Province.id == province_id,
                Province.department_id == department_id,
            )
        )
        return result.scalar_one_or_none()

    async def province_belongs_to_department(
        self,
        province_id: uuid.UUID,
        department_id: uuid.UUID,
    ) -> bool:
        result = await self.session.scalar(
            select(Province.id).where(
                Province.id == province_id,
                Province.department_id == department_id,
            )
        )
        return result is not None
