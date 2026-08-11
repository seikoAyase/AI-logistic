from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, func, ForeignKey, CheckConstraint, String, Numeric, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db.base import Base
from backend.shipments.enums import ShipmentStatus

if TYPE_CHECKING:
    from backend.users.models import User
    from backend.tracking.models import TrackingEvent
    from backend.issues.models import ShipmentIssue

class Shipment(Base):
    __tablename__ = "shipments"
    __table_args__ = (CheckConstraint("total_weight>0", name="ck_shipment_total_weight_positive"),
                      CheckConstraint("declared_value>=0", name="ck_shipment_declared_value_positive"))

    id: Mapped[int] = mapped_column(primary_key=True)
    tracking_number: Mapped[str] = mapped_column(unique=True, index=True, nullable=False)

    customer_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), index=True, nullable=False)

    status: Mapped[ShipmentStatus] = mapped_column(Enum(ShipmentStatus), nullable=False, default=ShipmentStatus.CREATED)

    origin_country: Mapped[str] = mapped_column(String(100), nullable=False)
    origin_city: Mapped[str] = mapped_column(String(100), nullable=False)
    origin_address: Mapped[str] = mapped_column(String(255), nullable=False)

    destination_country: Mapped[str] = mapped_column(String(100), nullable=False)
    destination_city: Mapped[str] = mapped_column(String(100), nullable=False)
    destination_address: Mapped[str] = mapped_column(String(255), nullable=False)

    total_weight: Mapped[Decimal] = mapped_column(Numeric(10,2), nullable=False)
    declared_value: Mapped[Decimal] = mapped_column(Numeric(12,2), nullable=False, default=0)

    estimated_delivery_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    delivered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    customer: Mapped["User"] = relationship(back_populates="shipments")
    items: Mapped[list["ShipmentItem"]] = relationship(back_populates="shipment", cascade="all, delete-orphan")
    tracking_events: Mapped[list["TrackingEvent"]] = relationship(back_populates="shipment", cascade="all, delete-orphan", order_by="TrackingEvent.created_at")
    issues: Mapped[list["ShipmentIssue"]] = relationship(back_populates="shipment",cascade="all, delete-orphan",)

class ShipmentItem(Base):
    __tablename__ = "shipment_items"

    __table_args_ = (CheckConstraint("quantity > 0", name="ck_shipment_items_quantity_positive"),
                     CheckConstraint("weight>0", name="ck_shipment_items_weight_positive"),
                     CheckConstraint("declared_value>=0", name="ck_shipment_items_declared_value_positive"),)

    id: Mapped[int] = mapped_column(primary_key=True)

    shipment_id: Mapped[int] = mapped_column(ForeignKey("shipments.id", ondelete="CASCADE"), index=True, nullable=False)

    name: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)

    weight: Mapped[Decimal] = mapped_column(Numeric(10,2), nullable=False)
    declared_value: Mapped[Decimal] = mapped_column(Numeric(12,2), nullable=False, default=0)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    shipment: Mapped["Shipment"] = relationship(back_populates="items")
    
    
