from __future__ import annotations

from fastapi import APIRouter, Depends, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from pydantic import BaseModel

from app.core.database import mongo_manager
from app.core.response import ApiResponse, success_response
from app.core.security import CurrentUser, require_permissions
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
from app.services.merchant_service import MerchantService

router = APIRouter(prefix="/merchant", tags=["Merchant Workspace"])


class ReturnOrderListSchema(BaseModel):
    items: list[dict]


def get_database() -> AsyncIOMotorDatabase:
    return mongo_manager.get_database()


def get_merchant_service(database: AsyncIOMotorDatabase = Depends(get_database)) -> MerchantService:
    return MerchantService(MerchantRepository(database))


@router.get("/workspace-overview", response_model=ApiResponse[WorkspaceOverviewSchema])
async def get_workspace_overview(
    _: CurrentUser = Depends(require_permissions("dashboard:view")),
    service: MerchantService = Depends(get_merchant_service),
) -> ApiResponse[WorkspaceOverviewSchema]:
    return success_response(await service.get_workspace_overview())


@router.get("/returns", response_model=ApiResponse[ReturnOrderListSchema])
async def list_return_orders(
    _: CurrentUser = Depends(require_permissions("order:view")),
    service: MerchantService = Depends(get_merchant_service),
) -> ApiResponse[ReturnOrderListSchema]:
    return success_response(ReturnOrderListSchema(items=await service.list_return_orders()))


@router.get("/logistics-settings", response_model=ApiResponse[LogisticsSettingSchema])
async def get_logistics_settings(
    _: CurrentUser = Depends(require_permissions("logistics:view")),
    service: MerchantService = Depends(get_merchant_service),
) -> ApiResponse[LogisticsSettingSchema]:
    return success_response(await service.get_logistics_settings())


@router.put("/logistics-settings", response_model=ApiResponse[LogisticsSettingSchema])
async def update_logistics_settings(
    payload: LogisticsSettingSchema,
    _: CurrentUser = Depends(require_permissions("logistics:edit")),
    service: MerchantService = Depends(get_merchant_service),
) -> ApiResponse[LogisticsSettingSchema]:
    return success_response(await service.update_logistics_settings(payload), message="Logistics settings updated.")


@router.get("/product-settings", response_model=ApiResponse[ProductSettingSchema])
async def get_product_settings(
    _: CurrentUser = Depends(require_permissions("product:view")),
    service: MerchantService = Depends(get_merchant_service),
) -> ApiResponse[ProductSettingSchema]:
    return success_response(await service.get_product_settings())


@router.put("/product-settings", response_model=ApiResponse[ProductSettingSchema])
async def update_product_settings(
    payload: ProductSettingSchema,
    _: CurrentUser = Depends(require_permissions("product:edit")),
    service: MerchantService = Depends(get_merchant_service),
) -> ApiResponse[ProductSettingSchema]:
    return success_response(await service.update_product_settings(payload), message="Product settings updated.")


@router.get("/marketing-overview", response_model=ApiResponse[MarketingOverviewSchema])
async def get_marketing_overview(
    _: CurrentUser = Depends(require_permissions("marketing:view")),
    service: MerchantService = Depends(get_merchant_service),
) -> ApiResponse[MarketingOverviewSchema]:
    return success_response(await service.get_marketing_overview())


@router.get("/campaigns", response_model=ApiResponse[MarketingCampaignListSchema])
async def list_campaigns(
    _: CurrentUser = Depends(require_permissions("marketing:view")),
    service: MerchantService = Depends(get_merchant_service),
) -> ApiResponse[MarketingCampaignListSchema]:
    return success_response(await service.list_campaigns())


@router.post("/campaigns", response_model=ApiResponse[MarketingCampaignResponseSchema], status_code=status.HTTP_201_CREATED)
async def create_campaign(
    payload: MarketingCampaignCreateSchema,
    _: CurrentUser = Depends(require_permissions("marketing:edit")),
    service: MerchantService = Depends(get_merchant_service),
) -> ApiResponse[MarketingCampaignResponseSchema]:
    return success_response(await service.create_campaign(payload), message="Campaign created.")


@router.patch("/campaigns/{campaign_id}", response_model=ApiResponse[MarketingCampaignResponseSchema])
async def update_campaign(
    campaign_id: str,
    payload: MarketingCampaignUpdateSchema,
    _: CurrentUser = Depends(require_permissions("marketing:edit")),
    service: MerchantService = Depends(get_merchant_service),
) -> ApiResponse[MarketingCampaignResponseSchema]:
    return success_response(await service.update_campaign(campaign_id, payload), message="Campaign updated.")


@router.get("/chat-threads", response_model=ApiResponse[ChatThreadListSchema])
async def list_chat_threads(
    _: CurrentUser = Depends(require_permissions("support:view")),
    service: MerchantService = Depends(get_merchant_service),
) -> ApiResponse[ChatThreadListSchema]:
    return success_response(await service.list_chat_threads())


@router.post("/chat-threads/{thread_id}/reply", response_model=ApiResponse[ChatThreadResponseSchema])
async def reply_chat_thread(
    thread_id: str,
    payload: ChatReplySchema,
    _: CurrentUser = Depends(require_permissions("support:reply")),
    service: MerchantService = Depends(get_merchant_service),
) -> ApiResponse[ChatThreadResponseSchema]:
    return success_response(await service.reply_chat_thread(thread_id, payload), message="Reply sent.")


@router.get("/reviews", response_model=ApiResponse[ReviewListSchema])
async def list_reviews(
    _: CurrentUser = Depends(require_permissions("support:view")),
    service: MerchantService = Depends(get_merchant_service),
) -> ApiResponse[ReviewListSchema]:
    return success_response(await service.list_reviews())


@router.patch("/reviews/{review_id}", response_model=ApiResponse[ReviewResponseSchema])
async def update_review(
    review_id: str,
    payload: ReviewUpdateSchema,
    _: CurrentUser = Depends(require_permissions("support:reply")),
    service: MerchantService = Depends(get_merchant_service),
) -> ApiResponse[ReviewResponseSchema]:
    return success_response(await service.update_review(review_id, payload), message="Review updated.")


@router.get("/store-settings", response_model=ApiResponse[StoreSettingsSchema])
async def get_store_settings(
    _: CurrentUser = Depends(require_permissions("store:view")),
    service: MerchantService = Depends(get_merchant_service),
) -> ApiResponse[StoreSettingsSchema]:
    return success_response(await service.get_store_settings())


@router.put("/store-settings", response_model=ApiResponse[StoreSettingsSchema])
async def update_store_settings(
    payload: StoreSettingsSchema,
    _: CurrentUser = Depends(require_permissions("store:edit")),
    service: MerchantService = Depends(get_merchant_service),
) -> ApiResponse[StoreSettingsSchema]:
    return success_response(await service.update_store_settings(payload), message="Store settings updated.")


@router.get("/store-decoration", response_model=ApiResponse[StoreDecorationSchema])
async def get_store_decoration(
    _: CurrentUser = Depends(require_permissions("store:view")),
    service: MerchantService = Depends(get_merchant_service),
) -> ApiResponse[StoreDecorationSchema]:
    return success_response(await service.get_store_decoration())


@router.put("/store-decoration", response_model=ApiResponse[StoreDecorationSchema])
async def update_store_decoration(
    payload: StoreDecorationSchema,
    _: CurrentUser = Depends(require_permissions("store:edit")),
    service: MerchantService = Depends(get_merchant_service),
) -> ApiResponse[StoreDecorationSchema]:
    return success_response(await service.update_store_decoration(payload), message="Store decoration updated.")


@router.get("/staff-members", response_model=ApiResponse[StaffMemberListSchema])
async def list_staff_members(
    _: CurrentUser = Depends(require_permissions("settings:view")),
    service: MerchantService = Depends(get_merchant_service),
) -> ApiResponse[StaffMemberListSchema]:
    return success_response(await service.list_staff())


@router.post("/staff-members", response_model=ApiResponse[StaffMemberResponseSchema], status_code=status.HTTP_201_CREATED)
async def create_staff_member(
    payload: StaffMemberCreateSchema,
    _: CurrentUser = Depends(require_permissions("settings:edit")),
    service: MerchantService = Depends(get_merchant_service),
) -> ApiResponse[StaffMemberResponseSchema]:
    return success_response(await service.create_staff(payload), message="Staff member created.")


@router.patch("/staff-members/{staff_id}", response_model=ApiResponse[StaffMemberResponseSchema])
async def update_staff_member(
    staff_id: str,
    payload: StaffMemberUpdateSchema,
    _: CurrentUser = Depends(require_permissions("settings:edit")),
    service: MerchantService = Depends(get_merchant_service),
) -> ApiResponse[StaffMemberResponseSchema]:
    return success_response(await service.update_staff(staff_id, payload), message="Staff member updated.")


@router.get("/account-settings", response_model=ApiResponse[AccountSettingSchema])
async def get_account_settings(
    _: CurrentUser = Depends(require_permissions("settings:view")),
    service: MerchantService = Depends(get_merchant_service),
) -> ApiResponse[AccountSettingSchema]:
    return success_response(await service.get_account_settings())


@router.put("/account-settings", response_model=ApiResponse[AccountSettingSchema])
async def update_account_settings(
    payload: AccountSettingSchema,
    _: CurrentUser = Depends(require_permissions("settings:edit")),
    service: MerchantService = Depends(get_merchant_service),
) -> ApiResponse[AccountSettingSchema]:
    return success_response(await service.update_account_settings(payload), message="Account settings updated.")


@router.get("/business-analytics", response_model=ApiResponse[BusinessAnalyticsSchema])
async def get_business_analytics(
    _: CurrentUser = Depends(require_permissions("analytics:view")),
    service: MerchantService = Depends(get_merchant_service),
) -> ApiResponse[BusinessAnalyticsSchema]:
    return success_response(await service.get_business_analytics())
