from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.db.base import get_db
from backend.users.models import User
from backend.core.dependencies import get_current_user
from backend.shipments.schemas import ShipmentCreate, ShipmentResponse
from backend.shipments.services import ShipmentService

router = APIRouter(prefix="/shipment", tags=["Shipments"])

db_dependency = Depends(get_db)
current_user_dependency = Depends(get_current_user)

@router.post("", response_model = ShipmentResponse, status_code=status.HTTP_201_CREATED)
async def create_shipment(data: ShipmentCreate, db: AsyncSession = db_dependency, current_user: User = current_user_dependency):
    service = ShipmentService(db)

    shipment = await service.create_shipment(
        customer_id=current_user.id,
        data= data,
    )

    return shipment

@router.get("", response_model=list[ShipmentResponse])
async def get_my_shipments(db: AsyncSession = db_dependency, current_user: User = current_user_dependency):
    service = ShipmentService(db)

    return await service.get_customer_shipments(customer_id=current_user.id)


@router.get("/tracking/{tracking_number}", response_model=ShipmentResponse)
async def get_by_tracking_number(
    tracking_number: str,
    db: AsyncSession = db_dependency,
    current_user: User = current_user_dependency,
):
    service = ShipmentService(db)
    return await service.get_shipment_by_tracking_number(
        tracking_number=tracking_number,
        customer_id=current_user.id,
    )

@router.get("/{shipment_id}", response_model=ShipmentResponse)
async def get_by_id(shipment_id: int, db: AsyncSession = db_dependency, current_user: User = current_user_dependency):

    service = ShipmentService(db)

    return await service.get_shipment_by_id(shipment_id=shipment_id, customer_id=current_user.id)


