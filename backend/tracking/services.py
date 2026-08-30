from fastapi import HTTPException, status

from sqlalchemy.orm import Session

from backend.shipments.models import Shipment
from backend.warehouses.models import Warehouse
from backend.shipments.repository import ShipmentRepository
from backend.tracking.models import TrackingEvent
from backend.tracking.repository import TrackingRepository
from backend.tracking.schemas import TrackingEventCreate
from backend.users.enums import UserRole
from backend.users.models import User
from backend.warehouses.models import WarehouseEmployee

class TrackingService:

    def __init__(self, db: Session):
        self.db = db
        self.tracking_repository = TrackingRepository(db)
        self.shipment_repository = ShipmentRepository(db)

    def create_event(self, shipment_id: int, current_user: User, data: TrackingEventCreate) -> TrackingEvent:

        shipment = self.shipment_repository.get_by_id(shipment_id)

        if shipment is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Shipment not found")

        if current_user.role not in {UserRole.ADMIN, UserRole.WAREHOUSE_MANAGER}:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
        if data.warehouse_id is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Warehouse is required")

        warehouse = self.db.query(Warehouse).filter(Warehouse.id == data.warehouse_id).first()
        if warehouse is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Warehouse not found")
        if not warehouse.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Warehouse inactive")

        if current_user.role == UserRole.WAREHOUSE_MANAGER:
            assignment = (self.db.query(WarehouseEmployee)
                           .filter(
                               WarehouseEmployee.user_id == current_user.id,
                               WarehouseEmployee.warehouse_id == data.warehouse_id,
                               WarehouseEmployee.position == "MANAGER",
                               WarehouseEmployee.is_active.is_(True),
                           )
                           .first())
            if assignment is None:
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Warehouse access denied")

        event = TrackingEvent(
            shipment_id = shipment.id,
            warehouse_id = data.warehouse_id,
            created_by = current_user.id,
            event_type = data.event_type,
            location = data.location,
            description = data.description,
        )

        self.tracking_repository.add(event)

        shipment.status = data.status

        try:
            self.db.commit()
            self.db.refresh(event)
        except Exception:
            self.db.rollback()
            raise

        return event

    def get_history(self, shipment_id: int, current_user: User) -> list[TrackingEvent]:

        shipment = self.shipment_repository.get_by_id(shipment_id=shipment_id)

        if shipment is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Shipment not found")
        if current_user.role != UserRole.ADMIN and shipment.customer_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Shipment access denied")
        return self.tracking_repository.get_history(shipment_id=shipment_id)

    def get_latest(self, shipment_id: int, current_user: User) -> TrackingEvent | None:

        shipment = self.shipment_repository.get_by_id(shipment_id=shipment_id)

        if shipment is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Shipment not found")

        if current_user.role != UserRole.ADMIN and shipment.customer_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Shipment access denied")

        return self.tracking_repository.get_latest_event(shipment_id=shipment_id)