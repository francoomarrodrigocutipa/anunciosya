import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_session
from app.locations.repository import LocationRepository
from app.locations.schemas import DepartmentResponse, ProvinceResponse
from app.locations.service import DepartmentNotFoundError, LocationService

router = APIRouter(prefix="/locations", tags=["locations"])
DatabaseSession = Annotated[AsyncSession, Depends(get_session)]


@router.get("/departments", response_model=list[DepartmentResponse])
async def list_departments(session: DatabaseSession) -> list[DepartmentResponse]:
    departments = await LocationService(LocationRepository(session)).list_departments()
    return [DepartmentResponse.model_validate(item) for item in departments]


@router.get(
    "/departments/{department_id}/provinces",
    response_model=list[ProvinceResponse],
)
async def list_provinces(
    department_id: uuid.UUID,
    session: DatabaseSession,
) -> list[ProvinceResponse]:
    service = LocationService(LocationRepository(session))
    try:
        provinces = await service.list_provinces(department_id)
    except DepartmentNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Departamento no disponible.",
        ) from exc
    return [ProvinceResponse.model_validate(item) for item in provinces]
