from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.shipments.models import Shipment


class ShipmentRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, shipment_id: int) -> Shipment | None:
        stmt = (
            select(Shipment)
            .where(Shipment.id == shipment_id)
            .options(selectinload(Shipment.items), selectinload(Shipment.tracking_events))
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_tracking_number(self, tracking_number: str) -> Shipment | None:
        stmt = (
            select(Shipment)
            .where(Shipment.tracking_number == tracking_number)
            .options(selectinload(Shipment.items), selectinload(Shipment.tracking_events))
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_customer_shipments(self, customer_id: int) -> list[Shipment]:
        stmt = (
            select(Shipment)
            .where(Shipment.customer_id == customer_id)
            .order_by(Shipment.created_at.desc())
            .options(selectinload(Shipment.items))
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    def add(self, shipment: Shipment) -> Shipment:
        self.db.add(shipment)
        return shipment