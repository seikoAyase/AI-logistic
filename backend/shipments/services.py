from decimal import Decimal
from uuid import uuid4

from fastapi import HTTPException, status

from sqlalchemy.orm import Session

from backend.shipments.models import Shipment, ShipmentItem
from backend.shipments.schemas import ShipmentCreate
from backend.shipments.enums import ShipmentStatus
from backend.shipments.repository import ShipmentRepository

class ShipmentService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = ShipmentRepository(db)

    async def create_shipment(self, customer_id: int, data: ShipmentCreate) -> Shipment:
        """service to create shipment"""

        total_weight = 0

        for item in data.items:
            item_total_weight = item.weight * item.quantity
            total_weight = total_weight + item_total_weight

        total_declared_value = 0

        for item in data.items:
            item_total_declared_value = item.declared_value * item.quantity
            total_declared_value = total_declared_value + item_total_declared_value

        tracking_number = self._generate_tracking_number()

        shipment = Shipment(tracking_number = tracking_number,
                            customer_id = customer_id,
                            status = ShipmentStatus.CREATED,

                            origin_country = data.origin_country,
                            origin_city = data.origin_city,
                            origin_address = data.origin_address,

                            destination_country = data.destination_country,
                            destination_city = data.destination_city,
                            destination_address = data.destination_address,

                            total_weight = total_weight,
                            declared_value = total_declared_value,)

        for item_data in data.items:
            item = ShipmentItem(
                name = item_data.name,
                description= item_data.description,
                quantity = item_data.quantity,
                weight=item_data.weight,
                declared_value=item_data.declared_value,
            )

            shipment.items.append(item)

        self.repository.add(shipment)

        try:
            await self.db.commit()
            await self.db.refresh(shipment)

        except Exception:
            await self.db.rollback()
            raise

        return shipment

    async def get_customer_shipments(self, customer_id: int) -> list[Shipment]:
        return await self.repository.get_customer_shipments(customer_id=customer_id)

    async def get_shipment_by_id(self, shipment_id:  int, customer_id: int) -> Shipment:
        shipment = await self.repository.get_by_id(shipment_id=shipment_id)

        if shipment is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, 
                                detail="Shipment not found")

        if shipment.customer_id != customer_id:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                detail="You don't have access to this shipment")

        return shipment

    async def get_shipment_by_tracking_number(self, tracking_number: str, customer_id: int) -> Shipment:

        shipment = await self.repository.get_by_tracking_number(tracking_number=tracking_number)

        if shipment is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, 
                                detail="Shipment not found")

        if shipment.customer_id != customer_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="You don't have access to this shipment")

        return shipment

    @staticmethod
    def _generate_tracking_number() -> str:
        return f"LOGI-{uuid4().hex[:12].upper()}"