from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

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


def _commit(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Resource conflicts with existing data")


class WarehouseService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = WarehouseRepository(db)

    def create_warehouse(self, current_user: User, data: WarehouseCreate) -> Warehouse:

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

        _commit(self.db)
        self.db.refresh(warehouse)

        return warehouse
    
    # name: str = Field(default=None, min_length=2, max_length=150)
    # code: str = Field(default=None, min_length=2, max_length=50)
    # country: str= Field(default=None, min_length=2, max_length=50)
    # city: str = Field(default=None, min_length=2, max_length=100)
    # address: str = Field(default=None, min_length=2, max_length=150)

    # is_active: bool = True

    def get_warehouse_by_id(self, current_user: User, warehouse_id: int) -> Warehouse:
        _require_role(current_user, UserRole.ADMIN, UserRole.WAREHOUSE_MANAGER)

        warehouse = self.repository.get_warehouse_by_id(warehouse_id)
        if warehouse is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Warehouse not found")

        self._ensure_manager_access(current_user, warehouse.id)
        return warehouse

    def get_warehouse_by_code(self, current_user: User, warehouse_code: str) -> Warehouse:
        _require_role(current_user, UserRole.ADMIN, UserRole.WAREHOUSE_MANAGER)

        warehouse = self.repository.get_warehouse_by_code(warehouse_code)
        if warehouse is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Warehouse not found")

        self._ensure_manager_access(current_user, warehouse.id)
        return warehouse

    def get_all_warehouses(self, current_user: User, active_only: bool = True) -> list[Warehouse]:
        _require_role(current_user, UserRole.ADMIN, UserRole.WAREHOUSE_MANAGER)

        if current_user.role == UserRole.WAREHOUSE_MANAGER:
            return self.repository.get_manager_warehouses(current_user.id, active_only)

        warehouses = self.repository.get_warehouse_all(active_only)
        return warehouses

    def update_warehouse(self, current_user: User, warehouse_id: int, data: WarehouseUpdate) -> Warehouse:
        _require_role(current_user, UserRole.ADMIN)

        warehouse = self.repository.get_warehouse_by_id(warehouse_id)
        if warehouse is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Warehouse not found")

        update_data = data.model_dump(exclude_unset=True)

        for field, value in update_data.items():
            setattr(warehouse, field, value)

        _commit(self.db)
        self.db.refresh(warehouse)

        return warehouse

    def deactivate_warehouse(self, current_user: User, warehouse_id: int):
        _require_role(current_user, UserRole.ADMIN)

        warehouse = self.repository.get_warehouse_by_id(warehouse_id)
        if warehouse is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Warehouse not found")

        warehouse.is_active = False

        _commit(self.db)
        self.db.refresh(warehouse)
        return warehouse

    def activate_warehouse(self, current_user: User, warehouse_id: int):
        _require_role(current_user, UserRole.ADMIN)

        warehouse = self.repository.get_warehouse_by_id(warehouse_id)
        if warehouse is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Warehouse not found")

        warehouse.is_active = True

        _commit(self.db)
        self.db.refresh(warehouse)
        return warehouse

    def _ensure_manager_access(self, current_user: User, warehouse_id: int) -> None:
        if current_user.role == UserRole.WAREHOUSE_MANAGER:
            assignment = self.repository.get_manager_assignment(current_user.id, warehouse_id)
            if assignment is None or assignment.position.value != "manager":
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Warehouse access denied")

class WarehouseEmployeeService:
    def __init__(self, db: Session):
        self.db = db
        self.warehouse_repository = WarehouseRepository(db)
        self.employee_repository = WarehouseEmployeeRepository(db)

    def assign_employee(
            self,
            current_user: User,
            data: WarehouseEmployeeCreate,
    ) -> WarehouseEmployee:
        _require_role(current_user, UserRole.ADMIN)

        warehouse = self.warehouse_repository.get_warehouse_by_id(data.warehouse_id)
        if warehouse is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Warehouse not found")

        if not warehouse.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                detail="Warehouse inactive")

        user = self.db.query(User).filter(User.id == data.user_id).first()
        if user is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="User not found")

        if not user.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                detail="User inactive")

        expected_role = {
            "manager": UserRole.WAREHOUSE_MANAGER,
            "operator": UserRole.WAREHOUSE_MANAGER,
        }.get(data.position.value)
        if expected_role is not None and user.role != expected_role:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User role does not match warehouse position",
            )

        existing_employee = (self.db.query(WarehouseEmployee)
                              .filter(
                                  WarehouseEmployee.user_id == data.user_id,
                                  WarehouseEmployee.warehouse_id == data.warehouse_id,
                              )
                              .first())
        if existing_employee is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                                detail="User already assigned to this warehouse")

        employee = WarehouseEmployee(
            user_id=data.user_id,
            warehouse_id=data.warehouse_id,
            position=data.position,
            is_active=data.is_active,
        )
        self.employee_repository.add(employee)

        _commit(self.db)
        self.db.refresh(employee)
        return employee

    def get_warehouse_employees(
            self,
            current_user: User,
            warehouse_id: int,
            active_only: bool = True,
    ) -> list[WarehouseEmployee]:
        _require_role(current_user, UserRole.ADMIN, UserRole.WAREHOUSE_MANAGER)

        warehouse = self.warehouse_repository.get_warehouse_by_id(warehouse_id)
        if warehouse is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Warehouse not found")

        if current_user.role == UserRole.WAREHOUSE_MANAGER and self.warehouse_repository.get_manager_assignment(current_user.id, warehouse_id) is None:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Warehouse access denied")

        return self.employee_repository.get_warehouse_employees(
            warehouse_id,
            active_only,
        )

    def update_employee(
            self,
            current_user: User,
            employee_id: int,
            data: WarehouseEmployeeUpdate,
    ) -> WarehouseEmployee:
        _require_role(current_user, UserRole.ADMIN)

        employee = self.employee_repository.get_by_id(employee_id)
        if employee is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Employee assignment not found")

        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(employee, field, value)

        _commit(self.db)
        self.db.refresh(employee)
        return employee

    def get_user_assignments(self, current_user: User, user_id: int, active_only: bool = True) -> list[WarehouseEmployee]:
        _require_role(current_user, UserRole.ADMIN)
        return self.employee_repository.get_user_assignments(user_id, active_only)

    def deactivate_employee(self, current_user: User, employee_id: int) -> WarehouseEmployee:
        _require_role(current_user, UserRole.ADMIN)
        employee = self.employee_repository.get_by_id(employee_id)
        if employee is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee assignment not found")
        employee.is_active = False
        _commit(self.db)
        self.db.refresh(employee)
        return employee

    def activate_employee(self, current_user: User, employee_id: int) -> WarehouseEmployee:
        _require_role(current_user, UserRole.ADMIN)
        employee = self.employee_repository.get_by_id(employee_id)
        if employee is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee assignment not found")
        warehouse = self.warehouse_repository.get_warehouse_by_id(employee.warehouse_id)
        if warehouse is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Warehouse not found")
        if not warehouse.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Warehouse inactive")
        employee.is_active = True
        _commit(self.db)
        self.db.refresh(employee)
        return employee