from fastapi import HTTPException, status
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
class WarehouseService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = WarehouseRepository(db)

    def create_warehouse(self, current_user: User, data: WarehouseCreate) -> Warehouse:

        if current_user.role != UserRole.ADMIN:
            raise PermissionError("Only admins can create warehouses")

        warehouse = Warehouse(
            name=data.name,
            code=data.code,
            country=data.country,
            city=data.city,
            address=data.address,
            is_active=data.is_active,
        )

        self.repository.add(warehouse)

        self.db.commit()
        self.db.refresh(warehouse)

        return warehouse
    
    # name: str = Field(default=None, min_length=2, max_length=150)
    # code: str = Field(default=None, min_length=2, max_length=50)
    # country: str= Field(default=None, min_length=2, max_length=50)
    # city: str = Field(default=None, min_length=2, max_length=100)
    # address: str = Field(default=None, min_length=2, max_length=150)

    # is_active: bool = True

    def get_warehouse_by_id(self, current_user: User, warehouse_id: int) -> Warehouse:
        if current_user.role not in {UserRole.ADMIN, UserRole.WAREHOUSE_MANAGER}:
            raise PermissionError("Only admins and managers can get warehouse by id")

        warehouse = self.repository.get_warehouse_by_id(warehouse_id)
        if warehouse is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Warehouse not found")

        return warehouse

    def get_warehouse_by_code(self, current_user: User, warehouse_code: str) -> Warehouse:
        if current_user.role not in {UserRole.ADMIN, UserRole.WAREHOUSE_MANAGER}:
            raise PermissionError("Only admins can get all warehouses")

        warehouse = self.repository.get_warehouse_by_code(warehouse_code)
        if warehouse is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Warehouse not found")

        return warehouse

    def get_all_warehouses(self, current_user: User, active_only: bool = True) -> list[Warehouse]:
        if current_user.role not in {UserRole.ADMIN, UserRole.WAREHOUSE_MANAGER}:
            raise PermissionError("Only admins can get all warehouses")

        warehouses = self.repository.get_warehouse_all(active_only)
        return warehouses

    def update_warehouse(self, current_user: User, warehouse_id: int, data: WarehouseUpdate) -> Warehouse:
        if current_user.role != UserRole.ADMIN:
            raise PermissionError("Only admins can get all warehouses")

        warehouse = self.repository.get_warehouse_by_id(warehouse_id)
        if warehouse is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Warehouse not found")

        update_data = data.model_dump(exclude_unset=True)

        for field, value in update_data.items():
            setattr(warehouse, field, value)

        self.db.commit()
        self.db.refresh(warehouse)

        return warehouse

    def deactivate_warehouse(self, current_user: User, warehouse_id: int):
        if current_user.role != UserRole.ADMIN:
            raise PermissionError("Only admins can deactivate warehouses")

        warehouse = self.repository.get_warehouse_by_id(warehouse_id)
        if warehouse is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Warehouse not found")

        warehouse.is_active = False

        self.db.commit()
        self.db.refresh(warehouse)
        return warehouse

    def activate_warehouse(self, current_user: User, warehouse_id: int):
        if current_user.role != UserRole.ADMIN:
            raise PermissionError("Only admins can activate warehouses")

        warehouse = self.repository.get_warehouse_by_id(warehouse_id)
        if warehouse is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Warehouse not found")

        warehouse.is_active = True

        self.db.commit()
        self.db.refresh(warehouse)
        return warehouse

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
        if current_user.role != UserRole.ADMIN:
            raise PermissionError("Only admins can assign employees")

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

        self.db.commit()
        self.db.refresh(employee)
        return employee

    def get_warehouse_employees(
            self,
            current_user: User,
            warehouse_id: int,
            active_only: bool = True,
    ) -> list[WarehouseEmployee]:
        if current_user.role not in {UserRole.ADMIN, UserRole.WAREHOUSE_MANAGER}:
            raise PermissionError("Only admins and managers can get employees")

        warehouse = self.warehouse_repository.get_warehouse_by_id(warehouse_id)
        if warehouse is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Warehouse not found")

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
        if current_user.role != UserRole.ADMIN:
            raise PermissionError("Only admins can update employees")

        employee = self.employee_repository.get_by_id(employee_id)
        if employee is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Employee assignment not found")

        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(employee, field, value)

        self.db.commit()
        self.db.refresh(employee)
        return employee