from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import TimestampedResponse


class OrderStatus(StrEnum):
    PENDING_PAYMENT = "PENDING_PAYMENT"
    PROCESSING = "PROCESSING"
    SHIPPED = "SHIPPED"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"
    REFUNDING = "REFUNDING"


class OrderItemSchema(BaseModel):
    product_id: str
    sku_id: str
    product_name: str
    sku_title: str
    image_url: str | None = None
    quantity: int = Field(..., ge=1)
    unit_price: Decimal = Field(..., gt=0)


class OrderCreateItemSchema(BaseModel):
    product_id: str
    sku_id: str
    quantity: int = Field(..., ge=1)


class ShippingAddressSchema(BaseModel):
    receiver_name: str
    phone: str
    province: str
    city: str
    district: str
    detail: str


class PaymentInfoSchema(BaseModel):
    payment_method: str
    payment_status: str
    transaction_id: str | None = None
    paid_at: datetime | None = None


class LogisticsInfoSchema(BaseModel):
    carrier: str | None = None
    tracking_no: str | None = None
    shipped_at: datetime | None = None
    delivery_deadline: datetime | None = None


class OrderStatusHistorySchema(BaseModel):
    from_status: OrderStatus | None = None
    to_status: OrderStatus
    changed_by: str
    note: str | None = None
    changed_at: datetime


class OrderBaseSchema(BaseModel):
    order_no: str
    customer_id: str
    customer_name: str
    channel: str
    status: OrderStatus
    total_amount: Decimal = Field(..., ge=0)
    shipping_fee: Decimal = Field(default=Decimal("0.00"), ge=0)
    note: str | None = None
    items: list[OrderItemSchema]
    shipping_address: ShippingAddressSchema
    payment_info: PaymentInfoSchema
    logistics_info: LogisticsInfoSchema = Field(default_factory=LogisticsInfoSchema)


class OrderResponseSchema(OrderBaseSchema, TimestampedResponse):
    id: str
    status_history: list[OrderStatusHistorySchema] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)


class OrderListResponseSchema(BaseModel):
    items: list[OrderResponseSchema]
    total: int


class OrderStatusUpdateSchema(BaseModel):
    target_status: OrderStatus
    note: str | None = None
    carrier: str | None = None
    tracking_no: str | None = None


class BulkShipOrderSchema(BaseModel):
    order_ids: list[str] = Field(..., min_length=1)
    carrier: str = Field(..., min_length=2, max_length=50)
    note: str | None = None


class OrderCreateSchema(BaseModel):
    customer_id: str
    customer_name: str
    channel: str
    note: str | None = None
    items: list[OrderCreateItemSchema]
    shipping_address: ShippingAddressSchema
    payment_method: str = "微信支付"
