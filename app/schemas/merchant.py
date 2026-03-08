from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import TimestampedResponse


class WorkspaceOverviewSchema(BaseModel):
    pending_payment_orders: int
    pending_shipment_orders: int
    shipped_orders: int
    refunding_orders: int
    active_products: int
    low_stock_products: int
    active_campaigns: int
    pending_reviews: int
    unread_chats: int


class LogisticsSettingSchema(BaseModel):
    warehouse_name: str
    contact_name: str
    contact_phone: str
    default_carrier: str
    pickup_window: str
    same_day_cutoff_hour: int = Field(..., ge=0, le=23)
    free_shipping_threshold: Decimal = Field(..., ge=0)
    enabled_channels: list[str] = Field(default_factory=list)
    address: str


class ProductSettingSchema(BaseModel):
    auto_publish_after_approval: bool = False
    allow_bundle_sale: bool = True
    show_low_stock_warning: bool = True
    low_stock_threshold: int = Field(default=10, ge=0)
    default_return_window_days: int = Field(default=7, ge=0)
    default_warranty_note: str = ""


class MarketingCampaignBaseSchema(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    campaign_type: str
    status: str
    budget: Decimal = Field(..., ge=0)
    roi_target: float = Field(..., ge=0)
    channel: str
    start_at: datetime
    end_at: datetime
    note: str | None = None


class MarketingCampaignCreateSchema(MarketingCampaignBaseSchema):
    pass


class MarketingCampaignUpdateSchema(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    campaign_type: str | None = None
    status: str | None = None
    budget: Decimal | None = Field(default=None, ge=0)
    roi_target: float | None = Field(default=None, ge=0)
    channel: str | None = None
    start_at: datetime | None = None
    end_at: datetime | None = None
    note: str | None = None


class MarketingCampaignResponseSchema(MarketingCampaignBaseSchema, TimestampedResponse):
    id: str

    model_config = ConfigDict(from_attributes=True)


class MarketingCampaignListSchema(BaseModel):
    items: list[MarketingCampaignResponseSchema]
    total: int


class MarketingOverviewSchema(BaseModel):
    active_campaigns: int
    total_budget: Decimal
    avg_roi_target: float
    coupon_count: int
    enabled_coupon_count: int


class ChatMessageSchema(BaseModel):
    sender: str
    content: str
    sent_at: datetime


class ChatThreadResponseSchema(TimestampedResponse):
    id: str
    customer_name: str
    channel: str
    topic: str
    unread_count: int
    ai_suggested_reply: str | None = None
    messages: list[ChatMessageSchema] = Field(default_factory=list)


class ChatThreadListSchema(BaseModel):
    items: list[ChatThreadResponseSchema]
    total: int


class ChatReplySchema(BaseModel):
    content: str = Field(..., min_length=1, max_length=500)


class ReviewResponseSchema(TimestampedResponse):
    id: str
    customer_name: str
    product_name: str
    rating: int = Field(..., ge=1, le=5)
    content: str
    status: str
    reply: str | None = None


class ReviewListSchema(BaseModel):
    items: list[ReviewResponseSchema]
    total: int


class ReviewUpdateSchema(BaseModel):
    status: str | None = None
    reply: str | None = Field(default=None, max_length=300)


class StoreSettingsSchema(BaseModel):
    store_name: str
    region: str
    industry: str
    contact_email: str
    support_phone: str
    announcement: str


class StoreDecorationSchema(BaseModel):
    theme_name: str
    hero_title: str
    hero_subtitle: str
    featured_sections: list[str] = Field(default_factory=list)
    primary_color: str = "#2f6f4f"


class StaffMemberBaseSchema(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    display_name: str = Field(..., min_length=2, max_length=50)
    email: str
    phone: str
    role_codes: list[str] = Field(default_factory=list)
    enabled: bool = True


class StaffMemberCreateSchema(StaffMemberBaseSchema):
    pass


class StaffMemberUpdateSchema(BaseModel):
    display_name: str | None = Field(default=None, min_length=2, max_length=50)
    email: str | None = None
    phone: str | None = None
    role_codes: list[str] | None = None
    enabled: bool | None = None


class StaffMemberResponseSchema(StaffMemberBaseSchema, TimestampedResponse):
    id: str


class StaffMemberListSchema(BaseModel):
    items: list[StaffMemberResponseSchema]
    total: int


class AccountSettingSchema(BaseModel):
    merchant_name: str
    login_email: str
    two_factor_enabled: bool = False
    notify_by_email: bool = True
    notify_by_sms: bool = False
    login_alert_enabled: bool = True


class BusinessAnalyticsSchema(BaseModel):
    gmv: Decimal
    paid_orders: int
    avg_order_value: Decimal
    refund_rate: float
    top_categories: list[str] = Field(default_factory=list)
    top_channels: list[str] = Field(default_factory=list)
