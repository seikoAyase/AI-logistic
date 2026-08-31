from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.tracking.models import TrackingEvent


class TrackingRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    def add(self, event: TrackingEvent) -> TrackingEvent:
        self.db.add(event)
        return event

    async def get_history(self, shipment_id: int) -> list[TrackingEvent]:
        stmt = (
            select(TrackingEvent)
            .where(TrackingEvent.shipment_id == shipment_id)
            .order_by(TrackingEvent.created_at.asc())
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_latest_event(self, shipment_id: int) -> TrackingEvent | None:
        stmt = (
            select(TrackingEvent)
            .where(TrackingEvent.shipment_id == shipment_id)
            .order_by(TrackingEvent.created_at.desc())
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()