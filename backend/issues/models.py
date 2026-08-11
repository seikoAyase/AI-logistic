from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db.base import Base
from backend.issues.enums import (
    ShipmentIssueSeverity,
    ShipmentIssueStatus,
    ShipmentIssueType,
)


if TYPE_CHECKING:
    from backend.shipments.models import Shipment
    from backend.users.models import User


class ShipmentIssue(Base):
    __tablename__ = "shipment_issues"

    id: Mapped[int] = mapped_column(primary_key=True)

    shipment_id: Mapped[int] = mapped_column(ForeignKey("shipments.id",ondelete="CASCADE",),nullable=False,index=True)
    reported_by: Mapped[int] = mapped_column(ForeignKey("users.id",ondelete="RESTRICT",),nullable=False,index=True,)

    issue_type: Mapped[ShipmentIssueType] = mapped_column(Enum(ShipmentIssueType),nullable=False,)
    status: Mapped[ShipmentIssueStatus] = mapped_column(Enum(ShipmentIssueStatus),nullable=False,default=ShipmentIssueStatus.OPEN,index=True,)
    severity: Mapped[ShipmentIssueSeverity] = mapped_column(Enum(ShipmentIssueSeverity),nullable=False,default=ShipmentIssueSeverity.MEDIUM,index=True,)
    description: Mapped[str] = mapped_column(String(1000),nullable=False,)
    resolution_note: Mapped[str | None] = mapped_column(String(1000),nullable=True,)

    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True),nullable=True,)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),server_default=func.now(),nullable=False,)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),server_default=func.now(),onupdate=func.now(),nullable=False,)

    shipment: Mapped["Shipment"] = relationship(back_populates="issues")
    reporter: Mapped["User"] = relationship(back_populates="reported_issues")