from datetime import datetime
from enum import Enum as PyEnum
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Boolean,  func, ForeignKey, UniqueConstraint, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db.base import Base

if TYPE_CHECKING: 
    from backend.users.models import User
    from backend.tracking.models import TrackingEvent

class WarehousePosition(str, PyEnum):
    MANAGER = "manager"
    OPERATOR = "operator"


class Warehouse(Base):
    __tablename__ = "warehouses"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(nullable=False)

    code: Mapped[str] = mapped_column(unique=True, index=True, nullable=False)
    country: Mapped[str] = mapped_column(nullable=False)
    city: Mapped[str] = mapped_column(nullable=False)
    address: Mapped[str] = mapped_column(nullable=False)

    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    employees: Mapped[list["WarehouseEmployee"]] = relationship(back_populates="warehouse", cascade="all, delete-orphan")
    tracking_events: Mapped[list["TrackingEvent"]] = relationship(back_populates="warehouse")


class WarehouseEmployee(Base):
    __tablename__ = "warehouseEmployee"
    __table_args__ = (UniqueConstraint("user_id", "warehouse_id", name="uq_warehouse_employee_user_warehouse"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id", ondelete="CASCADE"), nullable=False)

    position: Mapped[WarehousePosition] = mapped_column(Enum(WarehousePosition), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    assigned_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    warehouse: Mapped["Warehouse"] = relationship(back_populates="employees")
    user: Mapped["User"] = relationship(back_populates="warehouse_assignments")