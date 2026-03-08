from datetime import UTC, datetime
from typing import Any

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import ReturnDocument


class RBACRepository:
    def __init__(self, database: AsyncIOMotorDatabase) -> None:
        self.roles = database["roles"]
        self.users = database["users"]

    async def seed_roles(self, role_permission_map: dict[str, list[str]]) -> None:
        now = datetime.now(UTC)
        for code, permissions in role_permission_map.items():
            await self.roles.update_one(
                {"code": code},
                {
                    "$set": {
                        "name": code.replace("_", " ").title(),
                        "permissions": permissions,
                        "updated_at": now,
                    },
                    "$setOnInsert": {"created_at": now},
                },
                upsert=True,
            )

    async def list_roles(self) -> tuple[list[dict[str, Any]], int]:
        items = await self.roles.find().sort("created_at", -1).to_list(length=100)
        total = await self.roles.count_documents({})
        return items, total

    async def assign_roles_to_user(self, user_id: str, roles: list[str]) -> dict[str, Any] | None:
        if not ObjectId.is_valid(user_id):
            return None
        return await self.users.find_one_and_update(
            {"_id": ObjectId(user_id)},
            {"$set": {"roles": roles, "updated_at": datetime.now(UTC)}},
            return_document=ReturnDocument.AFTER,
        )

    async def update_role_permissions(self, role_code: str, permissions: list[str]) -> dict[str, Any] | None:
        return await self.roles.find_one_and_update(
            {"code": role_code},
            {"$set": {"permissions": permissions, "updated_at": datetime.now(UTC)}},
            return_document=ReturnDocument.AFTER,
        )

    async def get_permissions_for_roles(self, roles: list[str]) -> list[str]:
        if not roles:
            return []
        items = await self.roles.find({"code": {"$in": roles}}).to_list(length=100)
        permissions: set[str] = set()
        for item in items:
            permissions.update(item.get("permissions", []))
        return sorted(permissions)
