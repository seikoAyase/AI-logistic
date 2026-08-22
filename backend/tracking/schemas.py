from datetime import datetime

from pydantic import ConfigDict, BaseModel, Field

from backend.shipments.enums import ShipmentStatus
from backend.tracking.enums import TrackingEventType

class TrackingEventCreate(BaseModel):
    event_type: TrackingEventType
    status: ShipmentStatus

    warehouse_id: int | None=None

    location: str | None = Field(default=None, max_length=255)
    description: str | None = Field(default=None, max_length=255)

class TrackingEventResponse(BaseModel):
    id: int
    shipment_id: int

    event_type: TrackingEventType

    warehouse_id: int | None
    location: str | None
    description: str | None

    created_by: int | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


    