from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import TimestampedResponse


class CouponBaseSchema(BaseModel):
    name: str = Field(..., min_length=2, max_length=80)
    coupon_type: str = Field(..., min_length=2, max_length=40)
    amount: Decimal = Field(..., ge=0)
    min_order_amount: Decimal = Field(default=Decimal("0.00"), ge=0)
    applicable_scope: str = Field(default="ALL_PRODUCTS")
    valid_from: datetime
    valid_to: datetime
    enabled: bool = True


class CouponCreateSchema(CouponBaseSchema):
    pass


class CouponUpdateSchema(BaseModel):
    name: str | None = None
    coupon_type: str | None = None
    amount: Decimal | None = Field(default=None, ge=0)
    min_order_amount: Decimal | None = Field(default=None, ge=0)
    applicable_scope: str | None = None
    valid_from: datetime | None = None
    valid_to: datetime | None = None
    enabled: bool | None = None


class CouponResponseSchema(CouponBaseSchema, TimestampedResponse):
    id: str

    model_config = ConfigDict(from_attributes=True)


class CouponListResponseSchema(BaseModel):
    items: list[CouponResponseSchema]
    total: int
