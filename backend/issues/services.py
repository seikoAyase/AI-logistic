from datetime import datetime, timezone
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.issues.enums import ShipmentIssueStatus
from backend.issues.models import ShipmentIssue
from backend.issues.schemas import ShipmentIssueCreate, ShipmentIssueUpdate
from backend.shipments.models import Shipment
from backend.users.enums import UserRole
from backend.users.models import User


class ShipmentIssueService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, current_user: User, shipment_id: int, data: ShipmentIssueCreate) -> ShipmentIssue:
        shipment = await self._get_shipment(shipment_id)
        if shipment.customer_id != current_user.id and current_user.role != UserRole.ADMIN:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Shipment access denied")

        issue = ShipmentIssue(
            shipment_id=shipment.id,
            reported_by=current_user.id,
            issue_type=data.issue_type,
            severity=data.severity,
            description=data.description,
        )
        self.db.add(issue)
        await self.db.commit()
        await self.db.refresh(issue)
        return issue

    async def get_for_shipment(self, current_user: User, shipment_id: int) -> list[ShipmentIssue]:
        shipment = await self._get_shipment(shipment_id)
        if shipment.customer_id != current_user.id and current_user.role != UserRole.ADMIN:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Shipment access denied")

        stmt = (
            select(ShipmentIssue)
            .where(ShipmentIssue.shipment_id == shipment_id)
            .order_by(ShipmentIssue.created_at.desc())
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def update(self, current_user: User, issue_id: int, data: ShipmentIssueUpdate) -> ShipmentIssue:
        if current_user.role != UserRole.ADMIN:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")

        stmt = select(ShipmentIssue).where(ShipmentIssue.id == issue_id)
        result = await self.db.execute(stmt)
        issue = result.scalar_one_or_none()

        if issue is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Issue not found")

        changes = data.model_dump(exclude_unset=True)
        for field, value in changes.items():
            setattr(issue, field, value)

        if data.status == ShipmentIssueStatus.RESOLVED and issue.resolved_at is None:
            issue.resolved_at = datetime.now(timezone.utc)
        elif data.status is not None and data.status != ShipmentIssueStatus.RESOLVED:
            issue.resolved_at = None

        await self.db.commit()
        await self.db.refresh(issue)
        return issue

    async def _get_shipment(self, shipment_id: int) -> Shipment:
        stmt = select(Shipment).where(Shipment.id == shipment_id)
        result = await self.db.execute(stmt)
        shipment = result.scalar_one_or_none()
        if shipment is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Shipment not found")
        return shipment
