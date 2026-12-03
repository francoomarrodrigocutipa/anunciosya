import uuid

from app.locations.models import Department, Province
from app.locations.repository import LocationRepository


class DepartmentNotFoundError(Exception):
    pass


class LocationService:
    def __init__(self, repository: LocationRepository) -> None:
        self.repository = repository

    async def list_departments(self) -> list[Department]:
        return await self.repository.list_departments()

    async def list_provinces(self, department_id: uuid.UUID) -> list[Province]:
        if await self.repository.get_department(department_id) is None:
            raise DepartmentNotFoundError
        return await self.repository.list_provinces(department_id)
