from datetime import UTC, datetime
from typing import Any

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import ReturnDocument


class ProductRepository:
    """MongoDB repository for gardening products."""

    def __init__(self, database: AsyncIOMotorDatabase) -> None:
        self.collection = database["products"]

    async def seed_demo_products(self) -> None:
        now = datetime.now(UTC)
        products = [
            {
                "name": "阳台滴灌入门套装",
                "subtitle": "适合家庭阳台灌溉改造",
                "product_kind": "STANDARD",
                "category": "POT_ACCESSORY",
                "brand": "GardenPro",
                "status": "ACTIVE",
                "tags": ["滴灌", "阳台", "入门"],
                "description": "包含软管、三通、滴头和快速接头，适合阳台种植场景。",
                "dynamic_attributes": {"适用场景": "阳台", "材质": "PE", "安装难度": "入门"},
                "medias": [{"url": "/static/uploads/products/demo-irrigation-kit.png", "media_type": "image", "alt_text": "滴灌套装", "sort_order": 0}],
                "skus": [
                    {
                        "sku_id": "IRR-001",
                        "title": "基础 20 米版",
                        "barcode": None,
                        "price": 59.9,
                        "discount_price": 49.9,
                        "cost_price": 28.0,
                        "currency": "CNY",
                        "attributes": {"长度": "20 米"},
                        "inventory": {"quantity": 86, "safety_stock": 12, "warehouse_code": "DEFAULT"},
                        "pricing_meta": {},
                        "image_url": "/static/uploads/products/demo-irrigation-kit.png",
                    }
                ],
                "bundle_items": [],
            },
            {
                "name": "园艺修枝剪专业款",
                "subtitle": "适合花木修剪与枝条整理",
                "product_kind": "STANDARD",
                "category": "HAND_TOOL",
                "brand": "GreenLab",
                "status": "ACTIVE",
                "tags": ["修剪", "工具"],
                "description": "弹簧回弹设计，适合庭院和温室场景。",
                "dynamic_attributes": {"刀刃材质": "不锈钢", "重量": "220g", "适用对象": "花木枝条"},
                "medias": [{"url": "/static/uploads/products/demo-pruner.png", "media_type": "image", "alt_text": "修枝剪", "sort_order": 0}],
                "skus": [
                    {
                        "sku_id": "PRN-021",
                        "title": "经典黑柄款",
                        "barcode": None,
                        "price": 89.0,
                        "discount_price": 76.0,
                        "cost_price": 40.0,
                        "currency": "CNY",
                        "attributes": {"颜色": "黑色"},
                        "inventory": {"quantity": 42, "safety_stock": 8, "warehouse_code": "DEFAULT"},
                        "pricing_meta": {},
                        "image_url": "/static/uploads/products/demo-pruner.png",
                    }
                ],
                "bundle_items": [],
            },
            {
                "name": "育苗营养块 50 粒装",
                "subtitle": "适合番茄、辣椒、香草育苗",
                "product_kind": "STANDARD",
                "category": "SEED",
                "brand": "SeedNest",
                "status": "ACTIVE",
                "tags": ["育苗", "耗材"],
                "description": "天然椰糠压制，浇水后快速膨胀，适合早春育苗。",
                "dynamic_attributes": {"包装规格": "50 粒", "适宜季节": "春秋", "保质期": "24 个月"},
                "medias": [{"url": "/static/uploads/products/demo-seed-block.png", "media_type": "image", "alt_text": "育苗营养块", "sort_order": 0}],
                "skus": [
                    {
                        "sku_id": "SED-050",
                        "title": "标准 50 粒装",
                        "barcode": None,
                        "price": 19.9,
                        "discount_price": 16.9,
                        "cost_price": 7.0,
                        "currency": "CNY",
                        "attributes": {"规格": "50 粒"},
                        "inventory": {"quantity": 160, "safety_stock": 20, "warehouse_code": "DEFAULT"},
                        "pricing_meta": {},
                        "image_url": "/static/uploads/products/demo-seed-block.png",
                    }
                ],
                "bundle_items": [],
            },
        ]
        for item in products:
            await self.collection.update_one(
                {"name": item["name"]},
                {"$set": {**item, "updated_at": now}, "$setOnInsert": {"created_at": now}},
                upsert=True,
            )

    async def create(self, document: dict[str, Any]) -> dict[str, Any]:
        now = datetime.now(UTC)
        payload = {
            **document,
            "created_at": now,
            "updated_at": now,
        }
        result = await self.collection.insert_one(payload)
        payload["_id"] = result.inserted_id
        return payload

    async def find_by_id(self, product_id: str) -> dict[str, Any] | None:
        if not ObjectId.is_valid(product_id):
            return None
        return await self.collection.find_one({"_id": ObjectId(product_id)})

    async def list_products(
        self,
        skip: int = 0,
        limit: int = 20,
        keyword: str | None = None,
        status: str | None = None,
    ) -> tuple[list[dict[str, Any]], int]:
        query: dict[str, Any] = {}
        if keyword:
            query["$or"] = [
                {"name": {"$regex": keyword, "$options": "i"}},
                {"brand": {"$regex": keyword, "$options": "i"}},
            ]
        if status:
            query["status"] = status
        cursor = self.collection.find(query).sort("created_at", -1).skip(skip).limit(limit)
        items = await cursor.to_list(length=limit)
        total = await self.collection.count_documents(query)
        return items, total

    async def update_discount_price(
        self,
        product_id: str,
        sku_id: str,
        discount_price: float,
        adjustment_reason: str,
    ) -> dict[str, Any] | None:
        if not ObjectId.is_valid(product_id):
            return None

        now = datetime.now(UTC)
        query = {"_id": ObjectId(product_id), "skus.sku_id": sku_id}
        update = {
            "$set": {
                "skus.$.discount_price": discount_price,
                "skus.$.pricing_meta.last_adjusted_reason": adjustment_reason,
                "skus.$.pricing_meta.last_adjusted_at": now,
                "updated_at": now,
            }
        }
        result = await self.collection.find_one_and_update(query, update, return_document=ReturnDocument.AFTER)
        return result

    async def update_product(self, product_id: str, updates: dict[str, Any]) -> dict[str, Any] | None:
        if not ObjectId.is_valid(product_id):
            return None
        updates["updated_at"] = datetime.now(UTC)
        return await self.collection.find_one_and_update(
            {"_id": ObjectId(product_id)},
            {"$set": updates},
            return_document=ReturnDocument.AFTER,
        )

    async def deduct_inventory(self, product_id: str, sku_id: str, quantity: int) -> dict[str, Any] | None:
        if not ObjectId.is_valid(product_id):
            return None
        document = await self.find_by_id(product_id)
        if document is None:
            return None
        updated = False
        for sku in document.get("skus", []):
            if sku.get("sku_id") == sku_id:
                inventory = sku.setdefault("inventory", {})
                current_quantity = inventory.get("quantity", 0)
                if current_quantity < quantity:
                    return None
                inventory["quantity"] = current_quantity - quantity
                updated = True
                break
        if not updated:
            return None
        return await self.update_product(product_id, {"skus": document["skus"]})
