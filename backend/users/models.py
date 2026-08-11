from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Boolean, Enum, func 
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db.base import Base
from backend.users.enums import UserRole

if TYPE_CHECKING: 
    from backend.warehouses.models import WarehouseEmployee
    from backend.shipments.models import Shipment
    from backend.tracking.models import TrackingEvent
    from backend.issues.models import ShipmentIssue

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(unique=True, nullable=False, index=True)
    hashed_password: Mapped[str] = mapped_column(nullable=False)
    full_name: Mapped[str] = mapped_column(nullable=False)

    role: Mapped[UserRole] = mapped_column(Enum(UserRole), nullable=False, default=UserRole.CUSTOMER)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    warehouse_assignments: Mapped[list["WarehouseEmployee"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    shipments: Mapped[list["Shipment"]] = relationship(back_populates="customer")
    created_tracking_events: Mapped[list["TrackingEvent"]] = relationship(back_populates="creator")
    reported_issues: Mapped[list["ShipmentIssue"]] = relationship(back_populates="reporter")


