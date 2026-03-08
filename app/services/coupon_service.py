from fastapi import HTTPException, status

from app.repositories.coupon_repository import CouponRepository
from app.schemas.coupon import CouponCreateSchema, CouponListResponseSchema, CouponResponseSchema, CouponUpdateSchema


class CouponService:
    def __init__(self, repository: CouponRepository) -> None:
        self.repository = repository

    async def list_coupons(self, page: int = 1, page_size: int = 20, keyword: str | None = None, enabled: bool | None = None) -> CouponListResponseSchema:
        await self.repository.seed_demo_coupons()
        skip = (max(page, 1) - 1) * min(max(page_size, 1), 100)
        items, total = await self.repository.list_coupons(skip=skip, limit=page_size, keyword=keyword, enabled=enabled)
        return CouponListResponseSchema(items=[self._serialize(item) for item in items], total=total)

    async def create_coupon(self, payload: CouponCreateSchema) -> CouponResponseSchema:
        created = await self.repository.create(payload.model_dump(mode="python"))
        return self._serialize(created)

    async def update_coupon(self, coupon_id: str, payload: CouponUpdateSchema) -> CouponResponseSchema:
        updates = {key: value for key, value in payload.model_dump(mode="python").items() if value is not None}
        updated = await self.repository.update(coupon_id, updates)
        if updated is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Coupon not found.")
        return self._serialize(updated)

    async def delete_coupon(self, coupon_id: str) -> dict:
        deleted = await self.repository.delete(coupon_id)
        if not deleted:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Coupon not found.")
        return {"deleted": True, "coupon_id": coupon_id}

    def _serialize(self, document: dict) -> CouponResponseSchema:
        payload = {**document, "id": str(document["_id"])}
        payload.pop("_id", None)
        return CouponResponseSchema.model_validate(payload)
