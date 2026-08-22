from fastapi import HTTPException, status

from sqlalchemy.orm import Session

from backend.shipments.models import Shipment
from backend.warehouses.models import Warehouse
from backend.shipments.repository import ShipmentRepository
from backend.tracking.models import TrackingEvent
from backend.tracking.repository import TrackingRepository
from backend.tracking.schemas import TrackingEventCreate, TrackingEventResponse

class TrackingService:

    def __init__(self, db: Session):
        self.db = db
        self.tracking_repository = TrackingRepository(db)
        self.shipment_repository = ShipmentRepository(db)

    def create_event(self, shipment_id: int, customer_id: int, data: TrackingEventCreate) -> TrackingEvent:

        shipment = self.shipment_repository.get_by_id(shipment_id)

        if shipment is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Shipment not found")

        event = TrackingEvent(
            shipment_id = shipment.id,
            warehouse_id = data.warehouse_id,
            created_by = customer_id,
            event_type = data.event_type,
            location = data.location,
            description = data.description,
        )

        warehouse = (self.db.query(Warehouse)
                     .filter(Warehouse.id == data.warehouse_id)
                     .first())

        if warehouse is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Warehouse not found")


        self.tracking_repository.add(event)

        shipment.status = data.status

        try:
            self.db.commit()
            self.db.refresh(event)
        except Exception:
            self.db.rollback()
            raise

        return event

    def get_history(self, shipment_id: int, customer_id: int) -> list[TrackingEvent]:

        shipment = self.shipment_repository.get_by_id(shipment_id=shipment_id)

        if shipment is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Shipment not found")

        if shipment.customer_id != customer_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="You don't have access to this shipment")

        return self.tracking_repository.get_history(shipment_id=shipment_id)

    def get_latest(self, shipment_id: int, customer_id: int) -> TrackingEvent | None: 

        shipment = self.shipment_repository.get_by_id(shipment_id=shipment_id)

        if shipment is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Shipment not found")

        if shipment.customer_id != customer_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="YOu don't have access to this shipment")

        return self.tracking_repository.get_latest_event(shipment_id=shipment_id)