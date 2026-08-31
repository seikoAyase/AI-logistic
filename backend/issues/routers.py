from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.dependencies import get_current_user
from backend.db.base import get_db
from backend.issues.schemas import ShipmentIssueCreate, ShipmentIssueResponse, ShipmentIssueUpdate
from backend.issues.services import ShipmentIssueService
from backend.users.models import User

router = APIRouter(prefix="/shipments", tags=["Shipment issues"])
db_dependency = Depends(get_db)
user_dependency = Depends(get_current_user)


@router.post("/{shipment_id}/issues", response_model=ShipmentIssueResponse, status_code=status.HTTP_201_CREATED)
async def create_issue(
    shipment_id: int,
    data: ShipmentIssueCreate,
    db: AsyncSession = db_dependency,
    current_user: User = user_dependency,
):
    return await ShipmentIssueService(db).create(current_user, shipment_id, data)


@router.get("/{shipment_id}/issues", response_model=list[ShipmentIssueResponse])
async def get_issues(
    shipment_id: int,
    db: AsyncSession = db_dependency,
    current_user: User = user_dependency,
):
    return await ShipmentIssueService(db).get_for_shipment(current_user, shipment_id)


@router.patch("/issues/{issue_id}", response_model=ShipmentIssueResponse)
async def update_issue(
    issue_id: int,
    data: ShipmentIssueUpdate,
    db: AsyncSession = db_dependency,
    current_user: User = user_dependency,
):
    return await ShipmentIssueService(db).update(current_user, issue_id, data)
