from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import TimestampedResponse


class UserBaseSchema(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    full_name: str = Field(..., min_length=2, max_length=50)
    phone: str | None = Field(default=None, max_length=20)
    roles: list[str] = Field(default_factory=list)
    source: str = Field(default="后台创建")
    status: str = Field(default="ACTIVE")


class UserCreateSchema(UserBaseSchema):
    password: str = Field(..., min_length=6, max_length=50)


class UserUpdateSchema(BaseModel):
    full_name: str | None = None
    phone: str | None = None
    source: str | None = None
    status: str | None = None
    roles: list[str] | None = None
    password: str | None = Field(default=None, min_length=6, max_length=50)


class UserResponseSchema(UserBaseSchema, TimestampedResponse):
    id: str

    model_config = ConfigDict(from_attributes=True)


class UserListResponseSchema(BaseModel):
    items: list[UserResponseSchema]
    total: int


class DashboardOverviewSchema(BaseModel):
    today_gmv: float
    paid_conversion_rate: float
    pending_shipments: int
    total_products: int
    active_products: int
    low_stock_products: int
    open_after_sales: int
    total_users: int
    active_users: int
    recent_updated_at: datetime
