from sqlalchemy.orm import Session
from backend.warehouses.models import WarehouseEmployee, Warehouse

class WarehouseRepository:
    def __init__(self, db: Session): 
        self.db = db

    def add(self, warehouse: Warehouse) -> Warehouse:
        self.db.add(warehouse)
        return warehouse   

    def get_warehouse_by_id(self, warehouse_id: int) -> Warehouse:
        return (self.db.query(Warehouse)
                        .filter(Warehouse.id == warehouse_id)
                        .first()
                        )

    def get_warehouse_by_code(self, warehouse_code: str) -> Warehouse:
        return (self.db.query(Warehouse)
                        .filter(Warehouse.code == warehouse_code)
                        .first())

    def get_warehouse_all(self, active_only: bool = True) -> list[Warehouse]:
        query = self.db.query(Warehouse)

        if active_only:
            query = query.filter(Warehouse.is_active.is_(True))

        return query.order_by(Warehouse.name.asc()).all()

    def get_manager_assignment(self, user_id: int, warehouse_id: int) -> WarehouseEmployee | None:
        return (self.db.query(WarehouseEmployee)
                .filter(
                    WarehouseEmployee.user_id == user_id,
                    WarehouseEmployee.warehouse_id == warehouse_id,
                    WarehouseEmployee.is_active.is_(True),
                )
                .first())

    def get_manager_warehouses(self, user_id: int, active_only: bool = True) -> list[Warehouse]:
        query = (self.db.query(Warehouse)
                 .join(WarehouseEmployee, WarehouseEmployee.warehouse_id == Warehouse.id)
                 .filter(
                     WarehouseEmployee.user_id == user_id,
                     WarehouseEmployee.is_active.is_(True),
                     WarehouseEmployee.position == "MANAGER",
                 ))
        if active_only:
            query = query.filter(Warehouse.is_active.is_(True))
        return query.order_by(Warehouse.name.asc()).all()


class WarehouseEmployeeRepository:
    def __init__(self, db: Session): 
        self.db = db

    def add(self, employee: WarehouseEmployee) -> WarehouseEmployee:
        self.db.add(employee)
        return employee 

    def get_by_id(self, employee_id: int) -> WarehouseEmployee:
        return (self.db.query(WarehouseEmployee)
                        .filter(WarehouseEmployee.id == employee_id)
                        .first())

    def get_warehouse_employees(
            self,
            warehouse_id: int,
            active_only: bool = True,
    ) -> list[WarehouseEmployee]:
        query = self.db.query(WarehouseEmployee).filter(
            WarehouseEmployee.warehouse_id == warehouse_id
        )

        if active_only:
            query = query.filter(WarehouseEmployee.is_active.is_(True))

        return query.order_by(WarehouseEmployee.assigned_at.asc()).all()

    def get_user_assignments(self, user_id: int, active_only: bool = True) -> list[WarehouseEmployee]:
        query = self.db.query(WarehouseEmployee).filter(WarehouseEmployee.user_id == user_id)
        if active_only:
            query = query.filter(WarehouseEmployee.is_active.is_(True))
        return query.order_by(WarehouseEmployee.assigned_at.asc()).all()

