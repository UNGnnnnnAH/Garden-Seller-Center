from datetime import UTC, datetime, timedelta
from typing import Any

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import ReturnDocument


class CouponRepository:
    def __init__(self, database: AsyncIOMotorDatabase) -> None:
        self.collection = database["coupons"]

    async def seed_demo_coupons(self) -> None:
        now = datetime.now(UTC)
        items = [
            {
                "name": "春播满减券",
                "coupon_type": "FULL_REDUCTION",
                "amount": 20.0,
                "min_order_amount": 99.0,
                "applicable_scope": "ALL_PRODUCTS",
                "valid_from": now,
                "valid_to": now + timedelta(days=30),
                "enabled": True,
            },
            {
                "name": "新客园艺折扣券",
                "coupon_type": "DISCOUNT",
                "amount": 15.0,
                "min_order_amount": 59.0,
                "applicable_scope": "NEW_CUSTOMERS",
                "valid_from": now,
                "valid_to": now + timedelta(days=20),
                "enabled": True,
            },
            {
                "name": "滴灌配件专区券",
                "coupon_type": "FULL_REDUCTION",
                "amount": 10.0,
                "min_order_amount": 49.0,
                "applicable_scope": "IRRIGATION_CATEGORY",
                "valid_from": now,
                "valid_to": now + timedelta(days=15),
                "enabled": False,
            },
        ]
        for item in items:
            await self.collection.update_one(
                {"name": item["name"]},
                {"$set": {**item, "updated_at": now}, "$setOnInsert": {"created_at": now}},
                upsert=True,
            )

    async def list_coupons(
        self,
        skip: int = 0,
        limit: int = 20,
        keyword: str | None = None,
        enabled: bool | None = None,
    ) -> tuple[list[dict[str, Any]], int]:
        query: dict[str, Any] = {}
        if keyword:
            query["name"] = {"$regex": keyword, "$options": "i"}
        if enabled is not None:
            query["enabled"] = enabled
        items = await self.collection.find(query).sort("created_at", -1).skip(skip).limit(limit).to_list(length=limit)
        total = await self.collection.count_documents(query)
        return items, total

    async def create(self, document: dict[str, Any]) -> dict[str, Any]:
        now = datetime.now(UTC)
        payload = {**document, "created_at": now, "updated_at": now}
        result = await self.collection.insert_one(payload)
        payload["_id"] = result.inserted_id
        return payload

    async def update(self, coupon_id: str, updates: dict[str, Any]) -> dict[str, Any] | None:
        if not ObjectId.is_valid(coupon_id):
            return None
        updates["updated_at"] = datetime.now(UTC)
        return await self.collection.find_one_and_update(
            {"_id": ObjectId(coupon_id)},
            {"$set": updates},
            return_document=ReturnDocument.AFTER,
        )

    async def delete(self, coupon_id: str) -> bool:
        if not ObjectId.is_valid(coupon_id):
            return False
        result = await self.collection.delete_one({"_id": ObjectId(coupon_id)})
        return result.deleted_count > 0
