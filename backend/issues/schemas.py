from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from backend.issues.enums import ShipmentIssueSeverity, ShipmentIssueStatus, ShipmentIssueType


class ShipmentIssueCreate(BaseModel):
    shipment_id: int
    issue_type: ShipmentIssueType
    severity: ShipmentIssueSeverity = ShipmentIssueSeverity.MEDIUM
    description: str = Field(min_length=1, max_length=1000)


class ShipmentIssueUpdate(BaseModel):
    status: ShipmentIssueStatus | None = None
    severity: ShipmentIssueSeverity | None = None
    resolution_note: str | None = Field(default=None, max_length=1000)


class ShipmentIssueResponse(BaseModel):
    id: int
    shipment_id: int
    reported_by: int
    issue_type: ShipmentIssueType
    status: ShipmentIssueStatus
    severity: ShipmentIssueSeverity
    description: str
    resolution_note: str | None
    resolved_at: datetime | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
