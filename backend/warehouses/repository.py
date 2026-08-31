from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from backend.warehouses.models import WarehouseEmployee, Warehouse


class WarehouseRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    def add(self, warehouse: Warehouse) -> Warehouse:
        self.db.add(warehouse)
        return warehouse

    async def get_warehouse_by_id(self, warehouse_id: int) -> Warehouse | None:
        stmt = select(Warehouse).where(Warehouse.id == warehouse_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_warehouse_by_code(self, warehouse_code: str) -> Warehouse | None:
        stmt = select(Warehouse).where(Warehouse.code == warehouse_code)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_warehouse_all(self, active_only: bool = True) -> list[Warehouse]:
        stmt = select(Warehouse).order_by(Warehouse.name.asc())
        if active_only:
            stmt = stmt.where(Warehouse.is_active.is_(True))
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_manager_assignment(self, user_id: int, warehouse_id: int) -> WarehouseEmployee | None:
        stmt = select(WarehouseEmployee).where(
            WarehouseEmployee.user_id == user_id,
            WarehouseEmployee.warehouse_id == warehouse_id,
            WarehouseEmployee.is_active.is_(True),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_manager_warehouses(self, user_id: int, active_only: bool = True) -> list[Warehouse]:
        stmt = (
            select(Warehouse)
            .join(WarehouseEmployee, WarehouseEmployee.warehouse_id == Warehouse.id)
            .where(
                WarehouseEmployee.user_id == user_id,
                WarehouseEmployee.is_active.is_(True),
                WarehouseEmployee.position == "MANAGER",
            )
            .order_by(Warehouse.name.asc())
        )
        if active_only:
            stmt = stmt.where(Warehouse.is_active.is_(True))
        result = await self.db.execute(stmt)
        return list(result.scalars().all())


class WarehouseEmployeeRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    def add(self, employee: WarehouseEmployee) -> WarehouseEmployee:
        self.db.add(employee)
        return employee

    async def get_by_id(self, employee_id: int) -> WarehouseEmployee | None:
        stmt = select(WarehouseEmployee).where(WarehouseEmployee.id == employee_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_warehouse_employees(
        self,
        warehouse_id: int,
        active_only: bool = True,
    ) -> list[WarehouseEmployee]:
        stmt = select(WarehouseEmployee).where(WarehouseEmployee.warehouse_id == warehouse_id)
        if active_only:
            stmt = stmt.where(WarehouseEmployee.is_active.is_(True))
        stmt = stmt.order_by(WarehouseEmployee.assigned_at.asc())
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_user_assignments(self, user_id: int, active_only: bool = True) -> list[WarehouseEmployee]:
        stmt = select(WarehouseEmployee).where(WarehouseEmployee.user_id == user_id)
        if active_only:
            stmt = stmt.where(WarehouseEmployee.is_active.is_(True))
        stmt = stmt.order_by(WarehouseEmployee.assigned_at.asc())
        result = await self.db.execute(stmt)
        return list(result.scalars().all())
