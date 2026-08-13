from sqlalchemy.orm import Session

from backend.tracking.models import TrackingEvent

class TrackingRepository:
    def __init__(self, db: Session):
        self.db = db

    def add(self, event: TrackingEvent) -> TrackingEvent:

        self.db.add(event)

        return event

    def get_history(self, shipment_id) -> list[TrackingEvent]:

        return (self.db.query(TrackingEvent)
                .filter(TrackingEvent.shipment_id == shipment_id)
                .order_by(TrackingEvent.created_at.asc())
                .all()
                )

    def get_latest_event(self, shipment_id) -> TrackingEvent | None:

        return (self.db.query(TrackingEvent)
                .filter(TrackingEvent.shipment_id == shipment_id)
                .order_by(TrackingEvent.created_at.desc())
                .first()
                )

    