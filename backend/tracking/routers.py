from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from backend.db.base import get_db
from backend.users.models import User
from backend.core.dependencies import get_current_user
from backend.tracking.services import TrackingService

from backend.tracking.schemas import TrackingEventCreate, TrackingEventResponse

router = APIRouter(prefix="/shipments", tags=["Tracking"])

db_dependency = Depends(get_db)
user_dependency = Depends(get_current_user)

@router.post("/{shipment_id}/tracking-events", response_model=TrackingEventResponse, status_code=status.HTTP_201_CREATED)
def create_tracking_event(shipment_id: int, data: TrackingEventCreate, db: Session = db_dependency, current_user: User = user_dependency):

    service = TrackingService(db)

    return service.create_event(
        shipment_id=shipment_id,
        customer_id=current_user.id,
        data=data,
    )

@router.get("/{shipment_id}/tracking", response_model=list[TrackingEventResponse])
def get_tracking_history(shipment_id: int, db: Session = db_dependency, current_user: User = user_dependency):

    service = TrackingService(db)

    return service.get_history(
        shipment_id=shipment_id,
        customer_id=current_user.id,
        )

@router.get("/{shipment_id}/tracking/latest", response_model=TrackingEventResponse | None)
def get_latest_tracking_event(shipment_id: int, db: Session = db_dependency, current_user: User = user_dependency):

    service = TrackingService(db)

    return service.get_latest(
        shipment_id=shipment_id,
        customer_id=current_user.id
    )