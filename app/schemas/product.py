from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from enum import StrEnum
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, computed_field, field_validator

from app.schemas.common import TimestampedResponse


class ProductStatus(StrEnum):
    DRAFT = "DRAFT"
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"


class ProductKind(StrEnum):
    STANDARD = "STANDARD"
    BUNDLE = "BUNDLE"


class ProductCategory(StrEnum):
    MECHANICAL_TOOL = "MECHANICAL_TOOL"
    HAND_TOOL = "HAND_TOOL"
    SEED = "SEED"
    LIVE_PLANT = "LIVE_PLANT"
    SOIL_FERTILIZER = "SOIL_FERTILIZER"
    POT_ACCESSORY = "POT_ACCESSORY"
    BUNDLE = "BUNDLE"


class BundleItemSchema(BaseModel):
    product_id: str
    sku_id: str
    quantity: int = Field(..., ge=1)


class ProductMediaSchema(BaseModel):
    url: str
    media_type: Literal["image", "video"] = "image"
    alt_text: str | None = None
    sort_order: int = Field(default=0, ge=0)


class InventorySchema(BaseModel):
    quantity: int = Field(..., ge=0)
    safety_stock: int = Field(default=0, ge=0)
    warehouse_code: str = Field(default="DEFAULT", min_length=1)


class PricingMetaSchema(BaseModel):
    last_adjusted_reason: str | None = None
    last_adjusted_at: datetime | None = None


class ProductSkuBaseSchema(BaseModel):
    sku_id: str = Field(..., min_length=2, max_length=64)
    title: str = Field(..., min_length=2, max_length=120)
    barcode: str | None = Field(default=None, max_length=64)
    price: Decimal = Field(..., gt=0)
    discount_price: Decimal | None = Field(default=None, gt=0)
    cost_price: Decimal | None = Field(default=None, ge=0)
    currency: str = Field(default="CNY", min_length=3, max_length=3)
    attributes: dict[str, Any] = Field(default_factory=dict)
    inventory: InventorySchema
    pricing_meta: PricingMetaSchema = Field(default_factory=PricingMetaSchema)
    image_url: str | None = None

    @field_validator("discount_price")
    @classmethod
    def validate_discount_price(cls, value: Decimal | None, info):
        if value is None:
            return value
        raw_price = info.data.get("price")
        if raw_price is not None and value > raw_price:
            raise ValueError("discount_price cannot be greater than price.")
        return value


class ProductSkuCreateSchema(ProductSkuBaseSchema):
    pass


class ProductSkuUpdateSchema(BaseModel):
    sku_id: str | None = None
    title: str | None = Field(default=None, min_length=2, max_length=120)
    barcode: str | None = Field(default=None, max_length=64)
    price: Decimal | None = Field(default=None, gt=0)
    discount_price: Decimal | None = Field(default=None, gt=0)
    cost_price: Decimal | None = Field(default=None, ge=0)
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    attributes: dict[str, Any] | None = None
    inventory: InventorySchema | None = None
    image_url: str | None = None


class ProductBaseSchema(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    subtitle: str | None = Field(default=None, max_length=255)
    product_kind: ProductKind = ProductKind.STANDARD
    category: ProductCategory
    brand: str | None = Field(default=None, max_length=80)
    status: ProductStatus = ProductStatus.DRAFT
    tags: list[str] = Field(default_factory=list)
    description: str | None = None
    dynamic_attributes: dict[str, Any] = Field(default_factory=dict)
    medias: list[ProductMediaSchema] = Field(default_factory=list)


class ProductCreateSchema(ProductBaseSchema):
    skus: list[ProductSkuCreateSchema] = Field(..., min_length=1)
    bundle_items: list[BundleItemSchema] = Field(default_factory=list)

    @field_validator("bundle_items")
    @classmethod
    def validate_bundle_items(cls, value: list[BundleItemSchema], info):
        product_kind = info.data.get("product_kind")
        if product_kind == ProductKind.BUNDLE and not value:
            raise ValueError("bundle product must contain bundle_items.")
        if product_kind != ProductKind.BUNDLE and value:
            raise ValueError("bundle_items are only allowed for bundle products.")
        return value


class ProductUpdateSchema(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    subtitle: str | None = Field(default=None, max_length=255)
    category: ProductCategory | None = None
    brand: str | None = Field(default=None, max_length=80)
    status: ProductStatus | None = None
    tags: list[str] | None = None
    description: str | None = None
    dynamic_attributes: dict[str, Any] | None = None
    medias: list[ProductMediaSchema] | None = None
    bundle_items: list[BundleItemSchema] | None = None
    skus: list[ProductSkuCreateSchema] | None = None


class ProductSkuResponseSchema(ProductSkuBaseSchema):
    @computed_field(return_type=bool)
    @property
    def is_discount_active(self) -> bool:
        return self.discount_price is not None and self.discount_price < self.price


class ProductResponseSchema(ProductBaseSchema, TimestampedResponse):
    id: str
    skus: list[ProductSkuResponseSchema]
    bundle_items: list[BundleItemSchema] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class CompetitorInsightSchema(BaseModel):
    competitor_name: str = Field(..., min_length=2, max_length=80)
    competitor_price: Decimal = Field(..., gt=0)
    confidence_score: float = Field(..., ge=0, le=1)
    note: str | None = None


class SmartPricingRequestSchema(BaseModel):
    product_id: str
    sku_id: str
    competitor: CompetitorInsightSchema
    floor_discount_rate: float = Field(default=0.85, gt=0, le=1)


class SmartPricingResultSchema(BaseModel):
    product_id: str
    sku_id: str
    original_price: Decimal
    old_discount_price: Decimal | None = None
    new_discount_price: Decimal
    competitor_price: Decimal
    applied: bool
    adjustment_reason: str


class ProductListResponseSchema(BaseModel):
    items: list[ProductResponseSchema]
    total: int


class ProductUploadResponseSchema(BaseModel):
    files: list[ProductMediaSchema]
