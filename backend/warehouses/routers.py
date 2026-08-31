from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.dependencies import get_current_user
from backend.db.base import get_db
from backend.users.models import User
from backend.warehouses.schemas import (
    WarehouseCreate,
    WarehouseEmployeeCreate,
    WarehouseEmployeeResponse,
    WarehouseEmployeeUpdate,
    WarehouseResponse,
    WarehouseUpdate,
)
from backend.warehouses.services import WarehouseEmployeeService, WarehouseService

router = APIRouter(prefix="/warehouses", tags=["Warehouses"])
db_dependency = Depends(get_db)
user_dependency = Depends(get_current_user)


@router.post("", response_model=WarehouseResponse, status_code=status.HTTP_201_CREATED)
async def create_warehouse(
    data: WarehouseCreate,
    db: AsyncSession = db_dependency,
    current_user: User = user_dependency,
):
    return await WarehouseService(db).create_warehouse(current_user, data)


@router.get("", response_model=list[WarehouseResponse])
async def get_warehouses(
    active_only: bool = Query(True),
    db: AsyncSession = db_dependency,
    current_user: User = user_dependency,
):
    return await WarehouseService(db).get_all_warehouses(current_user, active_only)


@router.get("/code/{warehouse_code}", response_model=WarehouseResponse)
async def get_warehouse_by_code(
    warehouse_code: str,
    db: AsyncSession = db_dependency,
    current_user: User = user_dependency,
):
    return await WarehouseService(db).get_warehouse_by_code(current_user, warehouse_code)


@router.get("/{warehouse_id}", response_model=WarehouseResponse)
async def get_warehouse(
    warehouse_id: int,
    db: AsyncSession = db_dependency,
    current_user: User = user_dependency,
):
    return await WarehouseService(db).get_warehouse_by_id(current_user, warehouse_id)


@router.patch("/{warehouse_id}", response_model=WarehouseResponse)
async def update_warehouse(
    warehouse_id: int,
    data: WarehouseUpdate,
    db: AsyncSession = db_dependency,
    current_user: User = user_dependency,
):
    return await WarehouseService(db).update_warehouse(current_user, warehouse_id, data)


@router.post("/{warehouse_id}/activate", response_model=WarehouseResponse)
async def activate_warehouse(
    warehouse_id: int,
    db: AsyncSession = db_dependency,
    current_user: User = user_dependency,
):
    return await WarehouseService(db).activate_warehouse(current_user, warehouse_id)


@router.post("/{warehouse_id}/deactivate", response_model=WarehouseResponse)
async def deactivate_warehouse(
    warehouse_id: int,
    db: AsyncSession = db_dependency,
    current_user: User = user_dependency,
):
    return await WarehouseService(db).deactivate_warehouse(current_user, warehouse_id)


@router.get("/{warehouse_id}/employees", response_model=list[WarehouseEmployeeResponse])
async def get_employees(
    warehouse_id: int,
    active_only: bool = Query(True),
    db: AsyncSession = db_dependency,
    current_user: User = user_dependency,
):
    return await WarehouseEmployeeService(db).get_warehouse_employees(current_user, warehouse_id, active_only)


@router.post("/employees", response_model=WarehouseEmployeeResponse, status_code=status.HTTP_201_CREATED)
async def assign_employee(
    data: WarehouseEmployeeCreate,
    db: AsyncSession = db_dependency,
    current_user: User = user_dependency,
):
    return await WarehouseEmployeeService(db).assign_employee(current_user, data)


@router.get("/employees/user/{user_id}", response_model=list[WarehouseEmployeeResponse])
async def get_user_assignments(
    user_id: int,
    active_only: bool = Query(True),
    db: AsyncSession = db_dependency,
    current_user: User = user_dependency,
):
    return await WarehouseEmployeeService(db).get_user_assignments(current_user, user_id, active_only)


@router.patch("/employees/{employee_id}", response_model=WarehouseEmployeeResponse)
async def update_employee(
    employee_id: int,
    data: WarehouseEmployeeUpdate,
    db: AsyncSession = db_dependency,
    current_user: User = user_dependency,
):
    return await WarehouseEmployeeService(db).update_employee(current_user, employee_id, data)


@router.post("/employees/{employee_id}/deactivate", response_model=WarehouseEmployeeResponse)
async def deactivate_employee(
    employee_id: int,
    db: AsyncSession = db_dependency,
    current_user: User = user_dependency,
):
    return await WarehouseEmployeeService(db).deactivate_employee(current_user, employee_id)


@router.post("/employees/{employee_id}/activate", response_model=WarehouseEmployeeResponse)
async def activate_employee(
    employee_id: int,
    db: AsyncSession = db_dependency,
    current_user: User = user_dependency,
):
    return await WarehouseEmployeeService(db).activate_employee(current_user, employee_id)
