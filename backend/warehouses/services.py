from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from backend.warehouses.models import Warehouse, WarehouseEmployee
from backend.warehouses.schemas import (
    WarehouseCreate,
    WarehouseUpdate,
    WarehouseEmployeeCreate,
    WarehouseEmployeeUpdate,
)
from backend.warehouses.repository import WarehouseRepository, WarehouseEmployeeRepository
from backend.users.models import User
from backend.users.enums import UserRole


def _require_role(current_user: User, *roles: UserRole) -> None:
    if current_user.role not in roles:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")


async def _commit(db: AsyncSession) -> None:
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Resource conflicts with existing data")


class WarehouseService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = WarehouseRepository(db)

    async def create_warehouse(self, current_user: User, data: WarehouseCreate) -> Warehouse:
        _require_role(current_user, UserRole.ADMIN)

        warehouse = Warehouse(
            name=data.name,
            code=data.code,
            country=data.country,
            city=data.city,
            address=data.address,
            is_active=data.is_active,
        )

        self.repository.add(warehouse)
        await _commit(self.db)
        await self.db.refresh(warehouse)
        return warehouse

    async def get_warehouse_by_id(self, current_user: User, warehouse_id: int) -> Warehouse:
        _require_role(current_user, UserRole.ADMIN, UserRole.WAREHOUSE_MANAGER)

        warehouse = await self.repository.get_warehouse_by_id(warehouse_id)
        if warehouse is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Warehouse not found")

        await self._ensure_manager_access(current_user, warehouse.id)
        return warehouse

    async def get_warehouse_by_code(self, current_user: User, warehouse_code: str) -> Warehouse:
        _require_role(current_user, UserRole.ADMIN, UserRole.WAREHOUSE_MANAGER)

        warehouse = await self.repository.get_warehouse_by_code(warehouse_code)
        if warehouse is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Warehouse not found")

        await self._ensure_manager_access(current_user, warehouse.id)
        return warehouse

    async def get_all_warehouses(self, current_user: User, active_only: bool = True) -> list[Warehouse]:
        _require_role(current_user, UserRole.ADMIN, UserRole.WAREHOUSE_MANAGER)

        if current_user.role == UserRole.WAREHOUSE_MANAGER:
            return await self.repository.get_manager_warehouses(current_user.id, active_only)

        return await self.repository.get_warehouse_all(active_only)

    async def update_warehouse(self, current_user: User, warehouse_id: int, data: WarehouseUpdate) -> Warehouse:
        _require_role(current_user, UserRole.ADMIN)

        warehouse = await self.repository.get_warehouse_by_id(warehouse_id)
        if warehouse is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Warehouse not found")

        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(warehouse, field, value)

        await _commit(self.db)
        await self.db.refresh(warehouse)
        return warehouse

    async def deactivate_warehouse(self, current_user: User, warehouse_id: int) -> Warehouse:
        _require_role(current_user, UserRole.ADMIN)

        warehouse = await self.repository.get_warehouse_by_id(warehouse_id)
        if warehouse is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Warehouse not found")

        warehouse.is_active = False
        await _commit(self.db)
        await self.db.refresh(warehouse)
        return warehouse

    async def activate_warehouse(self, current_user: User, warehouse_id: int) -> Warehouse:
        _require_role(current_user, UserRole.ADMIN)

        warehouse = await self.repository.get_warehouse_by_id(warehouse_id)
        if warehouse is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Warehouse not found")

        warehouse.is_active = True
        await _commit(self.db)
        await self.db.refresh(warehouse)
        return warehouse

    async def _ensure_manager_access(self, current_user: User, warehouse_id: int) -> None:
        if current_user.role == UserRole.WAREHOUSE_MANAGER:
            assignment = await self.repository.get_manager_assignment(current_user.id, warehouse_id)
            if assignment is None or assignment.position.value != "manager":
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Warehouse access denied")


class WarehouseEmployeeService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.warehouse_repository = WarehouseRepository(db)
        self.employee_repository = WarehouseEmployeeRepository(db)

    async def assign_employee(
        self,
        current_user: User,
        data: WarehouseEmployeeCreate,
    ) -> WarehouseEmployee:
        _require_role(current_user, UserRole.ADMIN)

        warehouse = await self.warehouse_repository.get_warehouse_by_id(data.warehouse_id)
        if warehouse is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Warehouse not found")

        if not warehouse.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Warehouse inactive")

        user_stmt = select(User).where(User.id == data.user_id)
        user_res = await self.db.execute(user_stmt)
        user = user_res.scalar_one_or_none()

        if user is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        if not user.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User inactive")

        expected_role = {
            "manager": UserRole.WAREHOUSE_MANAGER,
            "operator": UserRole.WAREHOUSE_MANAGER,
        }.get(data.position.value)
        if expected_role is not None and user.role != expected_role:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User role does not match warehouse position",
            )

        existing_stmt = select(WarehouseEmployee).where(
            WarehouseEmployee.user_id == data.user_id,
            WarehouseEmployee.warehouse_id == data.warehouse_id,
        )
        existing_res = await self.db.execute(existing_stmt)
        existing_employee = existing_res.scalar_one_or_none()

        if existing_employee is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User already assigned to this warehouse")

        employee = WarehouseEmployee(
            user_id=data.user_id,
            warehouse_id=data.warehouse_id,
            position=data.position,
            is_active=data.is_active,
        )
        self.employee_repository.add(employee)

        await _commit(self.db)
        await self.db.refresh(employee)
        return employee

    async def get_warehouse_employees(
        self,
        current_user: User,
        warehouse_id: int,
        active_only: bool = True,
    ) -> list[WarehouseEmployee]:
        _require_role(current_user, UserRole.ADMIN, UserRole.WAREHOUSE_MANAGER)

        warehouse = await self.warehouse_repository.get_warehouse_by_id(warehouse_id)
        if warehouse is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Warehouse not found")

        if current_user.role == UserRole.WAREHOUSE_MANAGER:
            assignment = await self.warehouse_repository.get_manager_assignment(current_user.id, warehouse_id)
            if assignment is None:
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Warehouse access denied")

        return await self.employee_repository.get_warehouse_employees(warehouse_id, active_only)

    async def update_employee(
        self,
        current_user: User,
        employee_id: int,
        data: WarehouseEmployeeUpdate,
    ) -> WarehouseEmployee:
        _require_role(current_user, UserRole.ADMIN)

        employee = await self.employee_repository.get_by_id(employee_id)
        if employee is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee assignment not found")

        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(employee, field, value)

        await _commit(self.db)
        await self.db.refresh(employee)
        return employee

    async def get_user_assignments(self, current_user: User, user_id: int, active_only: bool = True) -> list[WarehouseEmployee]:
        _require_role(current_user, UserRole.ADMIN)
        return await self.employee_repository.get_user_assignments(user_id, active_only)

    async def deactivate_employee(self, current_user: User, employee_id: int) -> WarehouseEmployee:
        _require_role(current_user, UserRole.ADMIN)
        employee = await self.employee_repository.get_by_id(employee_id)
        if employee is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee assignment not found")
        employee.is_active = False
        await _commit(self.db)
        await self.db.refresh(employee)
        return employee

    async def activate_employee(self, current_user: User, employee_id: int) -> WarehouseEmployee:
        _require_role(current_user, UserRole.ADMIN)
        employee = await self.employee_repository.get_by_id(employee_id)
        if employee is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee assignment not found")
        warehouse = await self.warehouse_repository.get_warehouse_by_id(employee.warehouse_id)
        if warehouse is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Warehouse not found")
        if not warehouse.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Warehouse inactive")
        employee.is_active = True
        await _commit(self.db)
        await self.db.refresh(employee)
        return employee