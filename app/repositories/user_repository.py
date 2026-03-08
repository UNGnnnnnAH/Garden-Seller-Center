from datetime import UTC, datetime
from typing import Any

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import ReturnDocument

from app.core.security import hash_password


class UserRepository:
    def __init__(self, database: AsyncIOMotorDatabase) -> None:
        self.collection = database["users"]

    async def seed_demo_users(self) -> None:
        if await self.collection.count_documents({}) > 0:
            await self.ensure_demo_passwords()
            return

        now = datetime.now(UTC)
        demo_users = [
            {
                "username": "admin",
                "full_name": "系统管理员",
                "phone": "13800000000",
                "roles": ["admin", "catalog_manager", "pricing_manager", "customer_service", "agent", "ops"],
                "source": "系统初始化",
                "status": "ACTIVE",
                "password_hash": hash_password("admin123"),
                "created_at": now,
                "updated_at": now,
            },
            {
                "username": "ops",
                "full_name": "运营专员",
                "phone": "13800000010",
                "roles": ["ops"],
                "source": "系统初始化",
                "status": "ACTIVE",
                "password_hash": hash_password("ops123456"),
                "created_at": now,
                "updated_at": now,
            },
            {
                "username": "service_liu",
                "full_name": "客服小刘",
                "phone": "13800000020",
                "roles": ["customer_service"],
                "source": "后台创建",
                "status": "ACTIVE",
                "password_hash": hash_password("service123"),
                "created_at": now,
                "updated_at": now,
            },
        ]
        await self.collection.insert_many(demo_users)

    async def ensure_demo_passwords(self) -> None:
        demo_passwords = {
            "admin": "admin123",
            "ops": "ops123456",
            "service_liu": "service123",
        }
        now = datetime.now(UTC)
        for username, password in demo_passwords.items():
            user = await self.collection.find_one({"username": username})
            if user is None:
                continue
            if user.get("password_hash"):
                continue
            await self.collection.update_one(
                {"_id": user["_id"]},
                {"$set": {"password_hash": hash_password(password), "updated_at": now}},
            )

    async def list_users(
        self,
        skip: int = 0,
        limit: int = 20,
        keyword: str | None = None,
        status: str | None = None,
    ) -> tuple[list[dict[str, Any]], int]:
        query: dict[str, Any] = {}
        if keyword:
            query["$or"] = [
                {"username": {"$regex": keyword, "$options": "i"}},
                {"full_name": {"$regex": keyword, "$options": "i"}},
                {"phone": {"$regex": keyword, "$options": "i"}},
            ]
        if status:
            query["status"] = status
        cursor = self.collection.find(query).sort("created_at", -1).skip(skip).limit(limit)
        items = await cursor.to_list(length=limit)
        total = await self.collection.count_documents(query)
        return items, total

    async def count_active_users(self) -> int:
        return await self.collection.count_documents({"status": "ACTIVE"})

    async def find_by_username(self, username: str) -> dict[str, Any] | None:
        return await self.collection.find_one({"username": username})

    async def create(self, document: dict[str, Any]) -> dict[str, Any]:
        now = datetime.now(UTC)
        payload = {**document, "created_at": now, "updated_at": now}
        result = await self.collection.insert_one(payload)
        payload["_id"] = result.inserted_id
        return payload

    async def update(self, user_id: str, updates: dict[str, Any]) -> dict[str, Any] | None:
        if not ObjectId.is_valid(user_id):
            return None
        updates["updated_at"] = datetime.now(UTC)
        return await self.collection.find_one_and_update(
            {"_id": ObjectId(user_id)},
            {"$set": updates},
            return_document=ReturnDocument.AFTER,
        )
