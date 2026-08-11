from sqlalchemy.orm import Session
from backend.shipments.models import Shipment

class ShipmentRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, shipment_id: int) -> Shipment | None:
        return (self.db.query(Shipment)
                .filter(Shipment.id == shipment_id)
                .first()
                )

    def get_by_tracking_number(self, tracking_number: str) -> Shipment | None:
        return (self.db.query(Shipment)
                .filter(Shipment.tracking_number == tracking_number)
                .first()
                )

    def get_customer_shipments(self, customer_id: int) -> list[Shipment]:
        return (self.db.query(Shipment)
                .filter(Shipment.customer_id == customer_id)
                .order_by(Shipment.created_at.desc())
                .all()
                )

    def add(self, shipment: Shipment) -> Shipment:
        self.db.add(shipment)
        return shipment