from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, func, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db.base import Base
from backend.tracking.enums import TrackingEventType

if TYPE_CHECKING:
    from backend.users.models import User
    from backend.shipments.models import Shipment
    from backend.warehouses.models import Warehouse

class TrackingEvent(Base):
    __tablename__ = "tracking_events"

    id: Mapped[int] = mapped_column(primary_key=True)
    shipment_id: Mapped[int] = mapped_column(ForeignKey("shipments.id", ondelete="CASCADE"), nullable=False, index=True)
    warehouse_id: Mapped[int | None] = mapped_column(ForeignKey("warehouses.id", ondelete="SET NULL"), nullable=False, index=True)
    created_by: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True)

    event_type: Mapped[TrackingEventType] = mapped_column(Enum(TrackingEventType), nullable=False)

    location: Mapped[str | None] = mapped_column(String(255),nullable=True) 
    description: Mapped[str | None] = mapped_column(String(500),nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)

    shipment: Mapped["Shipment"] = relationship(back_populates="tracking_events")
    warehouse: Mapped["Warehouse | None"] = relationship(back_populates="tracking_events")
    creator: Mapped["User"] = relationship(back_populates="created_tracking_events")