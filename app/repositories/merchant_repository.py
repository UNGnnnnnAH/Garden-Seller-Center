from __future__ import annotations

from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Any

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import ReturnDocument

from app.repositories.order_repository import OrderRepository


class MerchantRepository:
    def __init__(self, database: AsyncIOMotorDatabase) -> None:
        self.database = database
        self.settings = database["merchant_settings"]
        self.campaigns = database["marketing_campaigns"]
        self.chats = database["chat_threads"]
        self.reviews = database["reviews"]
        self.staff = database["staff_members"]
        self.orders = database["orders"]
        self.products = database["products"]
        self.coupons = database["coupons"]

    async def ensure_seed_data(self) -> None:
        await OrderRepository(self.database).seed_demo_orders()
        await self._ensure_settings_seed()
        await self._ensure_campaign_seed()
        await self._ensure_chat_seed()
        await self._ensure_review_seed()
        await self._ensure_staff_seed()

    async def _ensure_settings_seed(self) -> None:
        now = datetime.now(UTC)
        defaults = {
            "logistics": {
                "warehouse_name": "华东园艺仓",
                "contact_name": "陈发货",
                "contact_phone": "13800138000",
                "default_carrier": "顺丰速运",
                "pickup_window": "09:00-18:00",
                "same_day_cutoff_hour": 16,
                "free_shipping_threshold": 199.0,
                "enabled_channels": ["顺丰速运", "中通快递", "京东物流"],
                "address": "浙江省杭州市余杭区园艺路 88 号",
            },
            "product": {
                "auto_publish_after_approval": False,
                "allow_bundle_sale": True,
                "show_low_stock_warning": True,
                "low_stock_threshold": 10,
                "default_return_window_days": 7,
                "default_warranty_note": "园艺工具类商品支持 7 天问题退换。",
            },
            "store": {
                "store_name": "绿野园艺旗舰店",
                "region": "中国大陆",
                "industry": "园艺工具与耗材",
                "contact_email": "shop@gardenops.local",
                "support_phone": "400-800-2026",
                "announcement": "春季播种季进行中，欢迎关注新手种植套装和育苗耗材。",
            },
            "decoration": {
                "theme_name": "Green Future",
                "hero_title": "一站式园艺工具与种植解决方案",
                "hero_subtitle": "围绕新手入门、阳台种植、家庭园艺做场景化陈列。",
                "featured_sections": ["爆款种植套装", "春播专区", "工具保养指南"],
                "primary_color": "#2f6f4f",
            },
            "account": {
                "merchant_name": "绿野园艺旗舰店",
                "login_email": "admin@gardenops.local",
                "two_factor_enabled": False,
                "notify_by_email": True,
                "notify_by_sms": False,
                "login_alert_enabled": True,
            },
        }
        for key, value in defaults.items():
            exists = await self.settings.find_one({"key": key})
            if exists is None:
                await self.settings.insert_one({"key": key, "value": value, "created_at": now, "updated_at": now})

    async def _ensure_campaign_seed(self) -> None:
        if await self.campaigns.count_documents({}) > 0:
            return
        now = datetime.now(UTC)
        items = [
            {
                "name": "春播旺季新品加热",
                "campaign_type": "站内广告",
                "status": "ACTIVE",
                "budget": 3200.0,
                "roi_target": 2.8,
                "channel": "站内搜索",
                "start_at": now - timedelta(days=2),
                "end_at": now + timedelta(days=12),
                "note": "重点推广种子、营养土和育苗工具。",
                "created_at": now,
                "updated_at": now,
            },
            {
                "name": "新手种植套装优惠季",
                "campaign_type": "折扣活动",
                "status": "PLANNED",
                "budget": 1800.0,
                "roi_target": 2.3,
                "channel": "店铺首页",
                "start_at": now + timedelta(days=1),
                "end_at": now + timedelta(days=15),
                "note": "首页橱窗和新客优惠券联动。",
                "created_at": now,
                "updated_at": now,
            },
        ]
        await self.campaigns.insert_many(items)

    async def _ensure_chat_seed(self) -> None:
        if await self.chats.count_documents({}) > 0:
            return
        now = datetime.now(UTC)
        items = [
            {
                "customer_name": "李花匠",
                "channel": "站内聊天",
                "topic": "番茄苗叶片发黄怎么办",
                "unread_count": 2,
                "ai_suggested_reply": "先确认浇水频率和光照时长，可建议用户拍摄叶片近照并推荐通用营养液。",
                "messages": [
                    {"sender": "customer", "content": "我买的番茄苗叶子有点黄。", "sent_at": now - timedelta(hours=2)},
                    {"sender": "customer", "content": "是不是肥料放多了？", "sent_at": now - timedelta(hours=1, minutes=40)},
                ],
                "created_at": now - timedelta(days=1),
                "updated_at": now - timedelta(hours=1, minutes=40),
            },
            {
                "customer_name": "王阳台",
                "channel": "AI 客服",
                "topic": "剪枝剪保修",
                "unread_count": 0,
                "ai_suggested_reply": "可引导查看售后政策，并提示上传订单号和故障视频。",
                "messages": [
                    {"sender": "customer", "content": "剪枝剪卡住了，怎么申请售后？", "sent_at": now - timedelta(days=1)},
                    {"sender": "agent", "content": "您好，可以先提供订单号，我们协助判断。", "sent_at": now - timedelta(days=1, minutes=-6)},
                ],
                "created_at": now - timedelta(days=2),
                "updated_at": now - timedelta(days=1),
            },
        ]
        await self.chats.insert_many(items)

    async def _ensure_review_seed(self) -> None:
        if await self.reviews.count_documents({}) > 0:
            return
        now = datetime.now(UTC)
        items = [
            {
                "customer_name": "周园丁",
                "product_name": "新手阳台种植套装",
                "rating": 5,
                "content": "套装很全，适合刚开始养花的人。",
                "status": "PENDING_REPLY",
                "reply": None,
                "created_at": now - timedelta(days=2),
                "updated_at": now - timedelta(days=2),
            },
            {
                "customer_name": "吴苗苗",
                "product_name": "便携剪枝剪",
                "rating": 3,
                "content": "发货快，但说明书可以更详细。",
                "status": "REPLIED",
                "reply": "感谢建议，我们会补充图文版保养说明。",
                "created_at": now - timedelta(days=4),
                "updated_at": now - timedelta(days=3),
            },
        ]
        await self.reviews.insert_many(items)

    async def _ensure_staff_seed(self) -> None:
        if await self.staff.count_documents({}) > 0:
            return
        now = datetime.now(UTC)
        items = [
            {
                "username": "admin",
                "display_name": "店铺管理员",
                "email": "admin@gardenops.local",
                "phone": "13800001111",
                "role_codes": ["admin"],
                "enabled": True,
                "created_at": now,
                "updated_at": now,
            },
            {
                "username": "ops_jane",
                "display_name": "运营小简",
                "email": "ops@gardenops.local",
                "phone": "13800002222",
                "role_codes": ["ops", "catalog_manager"],
                "enabled": True,
                "created_at": now,
                "updated_at": now,
            },
        ]
        await self.staff.insert_many(items)

    async def get_setting(self, key: str) -> dict[str, Any]:
        await self.ensure_seed_data()
        document = await self.settings.find_one({"key": key})
        return document["value"]

    async def update_setting(self, key: str, value: dict[str, Any]) -> dict[str, Any]:
        await self.ensure_seed_data()
        now = datetime.now(UTC)
        updated = await self.settings.find_one_and_update(
            {"key": key},
            {"$set": {"value": value, "updated_at": now}, "$setOnInsert": {"created_at": now}},
            upsert=True,
            return_document=ReturnDocument.AFTER,
        )
        return updated["value"]

    async def list_campaigns(self) -> tuple[list[dict[str, Any]], int]:
        await self.ensure_seed_data()
        items = await self.campaigns.find({}).sort("updated_at", -1).to_list(length=200)
        total = await self.campaigns.count_documents({})
        return items, total

    async def create_campaign(self, payload: dict[str, Any]) -> dict[str, Any]:
        await self.ensure_seed_data()
        now = datetime.now(UTC)
        document = {**payload, "created_at": now, "updated_at": now}
        result = await self.campaigns.insert_one(document)
        document["_id"] = result.inserted_id
        return document

    async def update_campaign(self, campaign_id: str, updates: dict[str, Any]) -> dict[str, Any] | None:
        if not ObjectId.is_valid(campaign_id):
            return None
        updates["updated_at"] = datetime.now(UTC)
        return await self.campaigns.find_one_and_update(
            {"_id": ObjectId(campaign_id)},
            {"$set": updates},
            return_document=ReturnDocument.AFTER,
        )

    async def list_chat_threads(self) -> tuple[list[dict[str, Any]], int]:
        await self.ensure_seed_data()
        items = await self.chats.find({}).sort("updated_at", -1).to_list(length=100)
        total = await self.chats.count_documents({})
        return items, total

    async def add_chat_reply(self, thread_id: str, content: str) -> dict[str, Any] | None:
        if not ObjectId.is_valid(thread_id):
            return None
        now = datetime.now(UTC)
        return await self.chats.find_one_and_update(
            {"_id": ObjectId(thread_id)},
            {
                "$push": {"messages": {"sender": "agent", "content": content, "sent_at": now}},
                "$set": {"unread_count": 0, "updated_at": now},
            },
            return_document=ReturnDocument.AFTER,
        )

    async def list_reviews(self) -> tuple[list[dict[str, Any]], int]:
        await self.ensure_seed_data()
        items = await self.reviews.find({}).sort("updated_at", -1).to_list(length=100)
        total = await self.reviews.count_documents({})
        return items, total

    async def update_review(self, review_id: str, updates: dict[str, Any]) -> dict[str, Any] | None:
        if not ObjectId.is_valid(review_id):
            return None
        updates["updated_at"] = datetime.now(UTC)
        return await self.reviews.find_one_and_update(
            {"_id": ObjectId(review_id)},
            {"$set": updates},
            return_document=ReturnDocument.AFTER,
        )

    async def list_staff(self) -> tuple[list[dict[str, Any]], int]:
        await self.ensure_seed_data()
        items = await self.staff.find({}).sort("updated_at", -1).to_list(length=100)
        total = await self.staff.count_documents({})
        return items, total

    async def create_staff(self, payload: dict[str, Any]) -> dict[str, Any]:
        await self.ensure_seed_data()
        now = datetime.now(UTC)
        document = {**payload, "created_at": now, "updated_at": now}
        result = await self.staff.insert_one(document)
        document["_id"] = result.inserted_id
        return document

    async def update_staff(self, staff_id: str, updates: dict[str, Any]) -> dict[str, Any] | None:
        if not ObjectId.is_valid(staff_id):
            return None
        updates["updated_at"] = datetime.now(UTC)
        return await self.staff.find_one_and_update(
            {"_id": ObjectId(staff_id)},
            {"$set": updates},
            return_document=ReturnDocument.AFTER,
        )

    async def count_orders_by_status(self, status_value: str) -> int:
        return await self.orders.count_documents({"status": status_value})

    async def count_active_products(self) -> int:
        return await self.products.count_documents({"status": "ACTIVE"})

    async def count_low_stock_products(self, threshold: int) -> int:
        return await self.products.count_documents({"skus.inventory.quantity": {"$lte": threshold}})

    async def count_unread_chats(self) -> int:
        return await self.chats.count_documents({"unread_count": {"$gt": 0}})

    async def count_pending_reviews(self) -> int:
        return await self.reviews.count_documents({"status": "PENDING_REPLY"})

    async def count_active_campaigns(self) -> int:
        return await self.campaigns.count_documents({"status": "ACTIVE"})

    async def count_coupons(self) -> tuple[int, int]:
        total = await self.coupons.count_documents({})
        enabled = await self.coupons.count_documents({"enabled": True})
        return total, enabled

    async def aggregate_order_metrics(self) -> dict[str, Any]:
        pipeline = [
            {
                "$group": {
                    "_id": None,
                    "gmv": {"$sum": "$total_amount"},
                    "paid_orders": {"$sum": {"$cond": [{"$in": ["$status", ["PROCESSING", "SHIPPED", "DELIVERED"]]}, 1, 0]}},
                    "total_orders": {"$sum": 1},
                    "refund_orders": {"$sum": {"$cond": [{"$eq": ["$status", "REFUNDING"]}, 1, 0]}},
                }
            }
        ]
        rows = await self.orders.aggregate(pipeline).to_list(length=1)
        if not rows:
            return {"gmv": Decimal("0"), "paid_orders": 0, "total_orders": 0, "refund_orders": 0}
        row = rows[0]
        return {
            "gmv": Decimal(str(row.get("gmv", 0))),
            "paid_orders": row.get("paid_orders", 0),
            "total_orders": row.get("total_orders", 0),
            "refund_orders": row.get("refund_orders", 0),
        }

    async def top_product_categories(self) -> list[str]:
        pipeline = [{"$group": {"_id": "$category", "count": {"$sum": 1}}}, {"$sort": {"count": -1}}, {"$limit": 3}]
        rows = await self.products.aggregate(pipeline).to_list(length=3)
        return [row["_id"] for row in rows if row.get("_id")]

    async def top_order_channels(self) -> list[str]:
        pipeline = [{"$group": {"_id": "$channel", "count": {"$sum": 1}}}, {"$sort": {"count": -1}}, {"$limit": 3}]
        rows = await self.orders.aggregate(pipeline).to_list(length=3)
        return [row["_id"] for row in rows if row.get("_id")]

    async def list_return_orders(self) -> list[dict[str, Any]]:
        await self.ensure_seed_data()
        return await self.orders.find({"status": {"$in": ["REFUNDING", "CANCELLED"]}}).sort("updated_at", -1).to_list(length=100)
