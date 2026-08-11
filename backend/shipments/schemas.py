from decimal import Decimal
from datetime import datetime
from pydantic import ConfigDict, BaseModel, Field
from backend.shipments.enums import ShipmentStatus

class ShipmentItemCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    description: str | None = Field(default=None, max_length=500)

    quantity: int = Field(gt=0)
    weight: Decimal = Field(gt=0)
    declared_value: Decimal = Field(ge=0)

class ShipmentCreate(BaseModel):
    origin_country: str = Field(min_length=2, max_length=100)
    origin_city: str = Field(min_length=1, max_length=100)
    origin_address: str = Field(min_length=3, max_length=255)

    destination_country: str = Field(min_length=2, max_length=100)
    destination_city: str = Field(min_length=1, max_length=100)
    destination_address: str = Field(min_length=3, max_length=255)

    items: list[ShipmentItemCreate] = Field(min_length=1)

class ShipmentItemResponse(BaseModel):
    id: int 
    name: str
    description: str | None
    quantity: int 
    weight: Decimal
    declared_value: Decimal

    model_config = ConfigDict(from_attributes=True)

class ShipmentResponse(BaseModel):
    id: int 
    tracking_number: str

    customer_id: int
    status: ShipmentStatus

    origin_country: str
    origin_city: str
    origin_address: str

    destination_country: str
    destination_city: str
    destination_address: str

    total_weight: Decimal
    declared_value: Decimal

    estimated_delivery_at: datetime | None
    delivered_at: datetime | None

    created_at: datetime
    updated_at: datetime

    items: list[ShipmentItemCreate]

    model_config = ConfigDict(from_attributes=True)
    
