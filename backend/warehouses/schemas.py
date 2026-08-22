from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

from backend.warehouses.enums import WarehousePosition

class WarehouseCreate(BaseModel):
    name: str = Field(default=None, min_length=2, max_length=150)
    code: str = Field(default=None, min_length=2, max_length=50)
    country: str= Field(default=None, min_length=2, max_length=50)
    city: str = Field(default=None, min_length=2, max_length=100)
    address: str = Field(default=None, min_length=2, max_length=150)

    is_active: bool = True

class WarehouseUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=150)
    code: str | None = Field(default=None, min_length=2, max_length=50)
    country: str | None = Field(default=None, min_length=2, max_length=50)
    city: str | None = Field(default=None, min_length=2, max_length=100)
    address: str | None = Field(default=None, min_length=2, max_length=150)

    is_active: bool | None = None

class WarehouseResponse(BaseModel):
    id: int
    name: str

    code: str
    country: str
    city: str
    address: str

    is_active: bool

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
    # id: Mapped[int] = mapped_column(primary_key=True)
    # name: Mapped[str] = mapped_column(nullable=False)

    # code: Mapped[str] = mapped_column(unique=True, index=True, nullable=False)
    # country: Mapped[str] = mapped_column(nullable=False)
    # city: Mapped[str] = mapped_column(nullable=False)
    # address: Mapped[str] = mapped_column(nullable=False)

    # is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    # created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    # updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # employees: Mapped[list["WarehouseEmployee"]] = relationship(back_populates="warehouse", cascade="all, delete-orphan")
    # tracking_events: Mapped[list["TrackingEvent"]] = relationship(back_populates="warehouse")

class WarehouseEmployeeCreate(BaseModel):

    user_id: int = Field(gt=0)
    warehouse_id: int = Field(gt=0)
    position: WarehousePosition
    is_active: bool = True


class WarehouseEmployeeUpdate(BaseModel):
    position: WarehousePosition | None = None
    is_active: bool | None = None


class WarehouseEmployeeResponse(BaseModel):
    id: int
    user_id: int
    warehouse_id: int

    position: WarehousePosition
    is_active: bool

    assigned_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


    # id: Mapped[int] = mapped_column(primary_key=True)
    # user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    # warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id", ondelete="CASCADE"), nullable=False)

    # position: Mapped[WarehousePosition] = mapped_column(Enum(WarehousePosition), nullable=False)
    # is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # assigned_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    # updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # warehouse: Mapped["Warehouse"] = relationship(back_populates="employees")
    # user: Mapped["User"] = relationship(back_populates="warehouse_assignments")
    