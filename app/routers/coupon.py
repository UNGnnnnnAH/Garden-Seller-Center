from fastapi import APIRouter, Depends, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.database import mongo_manager
from app.core.response import ApiResponse, success_response
from app.core.security import require_permissions
from app.repositories.coupon_repository import CouponRepository
from app.schemas.coupon import CouponCreateSchema, CouponListResponseSchema, CouponResponseSchema, CouponUpdateSchema
from app.services.coupon_service import CouponService

router = APIRouter(prefix="/coupons", tags=["Coupons"])


def get_database() -> AsyncIOMotorDatabase:
    return mongo_manager.get_database()


def get_coupon_service(database: AsyncIOMotorDatabase = Depends(get_database)) -> CouponService:
    return CouponService(CouponRepository(database))


@router.get("", response_model=ApiResponse[CouponListResponseSchema], status_code=status.HTTP_200_OK)
async def list_coupons(
    page: int = 1,
    page_size: int = 20,
    keyword: str | None = None,
    enabled: bool | None = None,
    _: object = Depends(require_permissions("coupon:view")),
    service: CouponService = Depends(get_coupon_service),
) -> ApiResponse[CouponListResponseSchema]:
    return success_response(await service.list_coupons(page=page, page_size=page_size, keyword=keyword, enabled=enabled))


@router.post("", response_model=ApiResponse[CouponResponseSchema], status_code=status.HTTP_201_CREATED)
async def create_coupon(
    payload: CouponCreateSchema,
    _: object = Depends(require_permissions("coupon:create")),
    service: CouponService = Depends(get_coupon_service),
) -> ApiResponse[CouponResponseSchema]:
    return success_response(await service.create_coupon(payload), message="Coupon created.")


@router.patch("/{coupon_id}", response_model=ApiResponse[CouponResponseSchema], status_code=status.HTTP_200_OK)
async def update_coupon(
    coupon_id: str,
    payload: CouponUpdateSchema,
    _: object = Depends(require_permissions("coupon:edit")),
    service: CouponService = Depends(get_coupon_service),
) -> ApiResponse[CouponResponseSchema]:
    return success_response(await service.update_coupon(coupon_id, payload), message="Coupon updated.")


@router.delete("/{coupon_id}", response_model=ApiResponse[dict], status_code=status.HTTP_200_OK)
async def delete_coupon(
    coupon_id: str,
    _: object = Depends(require_permissions("coupon:edit")),
    service: CouponService = Depends(get_coupon_service),
) -> ApiResponse[dict]:
    return success_response(await service.delete_coupon(coupon_id), message="Coupon deleted.")
