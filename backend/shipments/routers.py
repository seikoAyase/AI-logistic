from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from backend.db.base import get_db
from backend.users.models import User
from backend.core.dependencies import get_current_user
from backend.shipments.schemas import ShipmentCreate, ShipmentResponse
from backend.shipments.services import ShipmentService

router = APIRouter(prefix="/shipment", tags=["Shipments"])

db_dependency = Depends(get_db)
current_user_dependency = Depends(get_current_user)

@router.post("", response_model = ShipmentResponse, status_code=status.HTTP_201_CREATED)
def create_shipment(data: ShipmentCreate, db: Session = db_dependency, current_user: User = current_user_dependency):
    service = ShipmentService(db)

    shipment = service.create_shipment(
        customer_id=current_user.id,
        data= data,
    )

    return shipment

@router.get("", response_model=list[ShipmentResponse])
def get_my_shipments(db: Session = db_dependency, current_user: User = current_user_dependency):
    service = ShipmentService(db)

    return service.get_customer_shipments(customer_id=current_user.id)


@router.get("/tracking/{tracking_number}", response_model=ShipmentResponse)
def get_by_tracking_number(
    tracking_number: str,
    db: Session = db_dependency,
    current_user: User = current_user_dependency,
):
    return ShipmentService(db).get_shipment_by_tracking_number(
        tracking_number=tracking_number,
        customer_id=current_user.id,
    )

@router.get("/{shipment_id}", response_model=ShipmentResponse)
def get_by_id(shipment_id: int, db: Session = db_dependency, current_user: User = current_user_dependency):

    service = ShipmentService(db)

    return service.get_shipment_by_id(shipment_id=shipment_id, customer_id=current_user.id)


