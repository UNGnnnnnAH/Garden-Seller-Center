from __future__ import annotations

from decimal import Decimal

from fastapi import HTTPException, status

from app.repositories.merchant_repository import MerchantRepository
from app.schemas.merchant import (
    AccountSettingSchema,
    BusinessAnalyticsSchema,
    ChatReplySchema,
    ChatThreadListSchema,
    ChatThreadResponseSchema,
    LogisticsSettingSchema,
    MarketingCampaignCreateSchema,
    MarketingCampaignListSchema,
    MarketingCampaignResponseSchema,
    MarketingCampaignUpdateSchema,
    MarketingOverviewSchema,
    ProductSettingSchema,
    ReviewListSchema,
    ReviewResponseSchema,
    ReviewUpdateSchema,
    StaffMemberCreateSchema,
    StaffMemberListSchema,
    StaffMemberResponseSchema,
    StaffMemberUpdateSchema,
    StoreDecorationSchema,
    StoreSettingsSchema,
    WorkspaceOverviewSchema,
)


class MerchantService:
    def __init__(self, repository: MerchantRepository) -> None:
        self.repository = repository

    async def get_workspace_overview(self) -> WorkspaceOverviewSchema:
        product_settings = await self.repository.get_setting("product")
        return WorkspaceOverviewSchema(
            pending_payment_orders=await self.repository.count_orders_by_status("PENDING_PAYMENT"),
            pending_shipment_orders=await self.repository.count_orders_by_status("PROCESSING"),
            shipped_orders=await self.repository.count_orders_by_status("SHIPPED"),
            refunding_orders=await self.repository.count_orders_by_status("REFUNDING"),
            active_products=await self.repository.count_active_products(),
            low_stock_products=await self.repository.count_low_stock_products(product_settings["low_stock_threshold"]),
            active_campaigns=await self.repository.count_active_campaigns(),
            pending_reviews=await self.repository.count_pending_reviews(),
            unread_chats=await self.repository.count_unread_chats(),
        )

    async def get_logistics_settings(self) -> LogisticsSettingSchema:
        return LogisticsSettingSchema.model_validate(await self.repository.get_setting("logistics"))

    async def update_logistics_settings(self, payload: LogisticsSettingSchema) -> LogisticsSettingSchema:
        return LogisticsSettingSchema.model_validate(
            await self.repository.update_setting("logistics", payload.model_dump(mode="python"))
        )

    async def get_product_settings(self) -> ProductSettingSchema:
        return ProductSettingSchema.model_validate(await self.repository.get_setting("product"))

    async def update_product_settings(self, payload: ProductSettingSchema) -> ProductSettingSchema:
        return ProductSettingSchema.model_validate(
            await self.repository.update_setting("product", payload.model_dump(mode="python"))
        )

    async def list_campaigns(self) -> MarketingCampaignListSchema:
        items, total = await self.repository.list_campaigns()
        return MarketingCampaignListSchema(items=[self._serialize_campaign(item) for item in items], total=total)

    async def create_campaign(self, payload: MarketingCampaignCreateSchema) -> MarketingCampaignResponseSchema:
        created = await self.repository.create_campaign(payload.model_dump(mode="python"))
        return self._serialize_campaign(created)

    async def update_campaign(
        self,
        campaign_id: str,
        payload: MarketingCampaignUpdateSchema,
    ) -> MarketingCampaignResponseSchema:
        updates = {key: value for key, value in payload.model_dump(mode="python").items() if value is not None}
        updated = await self.repository.update_campaign(campaign_id, updates)
        if updated is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campaign not found.")
        return self._serialize_campaign(updated)

    async def get_marketing_overview(self) -> MarketingOverviewSchema:
        campaigns, _ = await self.repository.list_campaigns()
        total_budget = sum(Decimal(str(item["budget"])) for item in campaigns) if campaigns else Decimal("0")
        avg_roi_target = round(sum(item["roi_target"] for item in campaigns) / len(campaigns), 2) if campaigns else 0.0
        coupon_count, enabled_coupon_count = await self.repository.count_coupons()
        return MarketingOverviewSchema(
            active_campaigns=sum(1 for item in campaigns if item["status"] == "ACTIVE"),
            total_budget=total_budget,
            avg_roi_target=avg_roi_target,
            coupon_count=coupon_count,
            enabled_coupon_count=enabled_coupon_count,
        )

    async def list_chat_threads(self) -> ChatThreadListSchema:
        items, total = await self.repository.list_chat_threads()
        return ChatThreadListSchema(items=[self._serialize_chat(item) for item in items], total=total)

    async def reply_chat_thread(self, thread_id: str, payload: ChatReplySchema) -> ChatThreadResponseSchema:
        updated = await self.repository.add_chat_reply(thread_id, payload.content)
        if updated is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat thread not found.")
        return self._serialize_chat(updated)

    async def list_reviews(self) -> ReviewListSchema:
        items, total = await self.repository.list_reviews()
        return ReviewListSchema(items=[self._serialize_review(item) for item in items], total=total)

    async def update_review(self, review_id: str, payload: ReviewUpdateSchema) -> ReviewResponseSchema:
        updates = {key: value for key, value in payload.model_dump(mode="python").items() if value is not None}
        updated = await self.repository.update_review(review_id, updates)
        if updated is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found.")
        return self._serialize_review(updated)

    async def get_store_settings(self) -> StoreSettingsSchema:
        return StoreSettingsSchema.model_validate(await self.repository.get_setting("store"))

    async def update_store_settings(self, payload: StoreSettingsSchema) -> StoreSettingsSchema:
        return StoreSettingsSchema.model_validate(await self.repository.update_setting("store", payload.model_dump(mode="python")))

    async def get_store_decoration(self) -> StoreDecorationSchema:
        return StoreDecorationSchema.model_validate(await self.repository.get_setting("decoration"))

    async def update_store_decoration(self, payload: StoreDecorationSchema) -> StoreDecorationSchema:
        return StoreDecorationSchema.model_validate(
            await self.repository.update_setting("decoration", payload.model_dump(mode="python"))
        )

    async def list_staff(self) -> StaffMemberListSchema:
        items, total = await self.repository.list_staff()
        return StaffMemberListSchema(items=[self._serialize_staff(item) for item in items], total=total)

    async def create_staff(self, payload: StaffMemberCreateSchema) -> StaffMemberResponseSchema:
        created = await self.repository.create_staff(payload.model_dump(mode="python"))
        return self._serialize_staff(created)

    async def update_staff(self, staff_id: str, payload: StaffMemberUpdateSchema) -> StaffMemberResponseSchema:
        updates = {key: value for key, value in payload.model_dump(mode="python").items() if value is not None}
        updated = await self.repository.update_staff(staff_id, updates)
        if updated is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Staff member not found.")
        return self._serialize_staff(updated)

    async def get_account_settings(self) -> AccountSettingSchema:
        return AccountSettingSchema.model_validate(await self.repository.get_setting("account"))

    async def update_account_settings(self, payload: AccountSettingSchema) -> AccountSettingSchema:
        return AccountSettingSchema.model_validate(
            await self.repository.update_setting("account", payload.model_dump(mode="python"))
        )

    async def get_business_analytics(self) -> BusinessAnalyticsSchema:
        metrics = await self.repository.aggregate_order_metrics()
        avg_order_value = (
            metrics["gmv"] / Decimal(metrics["paid_orders"])
            if metrics["paid_orders"] > 0
            else Decimal("0")
        )
        refund_rate = (
            round((metrics["refund_orders"] / metrics["total_orders"]) * 100, 2)
            if metrics["total_orders"] > 0
            else 0.0
        )
        return BusinessAnalyticsSchema(
            gmv=metrics["gmv"],
            paid_orders=metrics["paid_orders"],
            avg_order_value=avg_order_value.quantize(Decimal("0.01")),
            refund_rate=refund_rate,
            top_categories=await self.repository.top_product_categories(),
            top_channels=await self.repository.top_order_channels(),
        )

    async def list_return_orders(self) -> list[dict]:
        items = await self.repository.list_return_orders()
        return [
            {
                "id": str(item["_id"]),
                "order_no": item["order_no"],
                "customer_name": item["customer_name"],
                "status": item["status"],
                "total_amount": item["total_amount"],
                "updated_at": item["updated_at"],
            }
            for item in items
        ]

    def _serialize_campaign(self, document: dict) -> MarketingCampaignResponseSchema:
        payload = {**document, "id": str(document["_id"])}
        payload.pop("_id", None)
        return MarketingCampaignResponseSchema.model_validate(payload)

    def _serialize_chat(self, document: dict) -> ChatThreadResponseSchema:
        payload = {**document, "id": str(document["_id"])}
        payload.pop("_id", None)
        return ChatThreadResponseSchema.model_validate(payload)

    def _serialize_review(self, document: dict) -> ReviewResponseSchema:
        payload = {**document, "id": str(document["_id"])}
        payload.pop("_id", None)
        return ReviewResponseSchema.model_validate(payload)

    def _serialize_staff(self, document: dict) -> StaffMemberResponseSchema:
        payload = {**document, "id": str(document["_id"])}
        payload.pop("_id", None)
        return StaffMemberResponseSchema.model_validate(payload)
