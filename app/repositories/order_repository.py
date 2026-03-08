from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import ReturnDocument


class OrderRepository:
    def __init__(self, database: AsyncIOMotorDatabase) -> None:
        self.collection = database["orders"]

    async def list_orders(
        self,
        skip: int = 0,
        limit: int = 20,
        keyword: str | None = None,
        status: str | None = None,
    ) -> tuple[list[dict[str, Any]], int]:
        query: dict[str, Any] = {}
        if keyword:
            query["$or"] = [
                {"order_no": {"$regex": keyword, "$options": "i"}},
                {"customer_name": {"$regex": keyword, "$options": "i"}},
                {"items.sku_id": {"$regex": keyword, "$options": "i"}},
                {"items.product_name": {"$regex": keyword, "$options": "i"}},
            ]
        if status:
            query["status"] = status
        cursor = self.collection.find(query).sort("created_at", -1).skip(skip).limit(limit)
        items = await cursor.to_list(length=limit)
        total = await self.collection.count_documents(query)
        return items, total

    async def create(self, document: dict[str, Any]) -> dict[str, Any]:
        result = await self.collection.insert_one(document)
        document["_id"] = result.inserted_id
        return document

    async def find_by_id(self, order_id: str) -> dict[str, Any] | None:
        if not ObjectId.is_valid(order_id):
            return None
        return await self.collection.find_one({"_id": ObjectId(order_id)})

    async def seed_demo_orders(self) -> None:
        await self._normalize_legacy_orders()

        now = datetime.now(UTC)
        documents = [
            {
                "order_no": "G20260308001",
                "customer_id": "buyer_001",
                "customer_name": "张三",
                "channel": "店铺商品",
                "status": "PROCESSING",
                "total_amount": 299.00,
                "shipping_fee": 8.00,
                "note": "优先安排本周内发货",
                "items": [
                    {
                        "product_id": "demo_product_1",
                        "sku_id": "KIT-001",
                        "product_name": "阳台滴灌入门套装",
                        "sku_title": "基础版 20 米",
                        "image_url": "/static/uploads/products/demo-irrigation-kit.png",
                        "quantity": 1,
                        "unit_price": 299.00,
                    }
                ],
                "payment_info": {
                    "payment_method": "微信支付",
                    "payment_status": "PAID",
                    "transaction_id": "wx_20260308001",
                    "paid_at": now - timedelta(hours=8),
                },
                "logistics_info": {
                    "carrier": None,
                    "tracking_no": None,
                    "shipped_at": None,
                    "delivery_deadline": now + timedelta(days=3),
                },
                "status_history": [
                    {
                        "from_status": None,
                        "to_status": "PROCESSING",
                        "changed_by": "system",
                        "note": "订单创建并付款成功",
                        "changed_at": now - timedelta(hours=8),
                    }
                ],
                "shipping_address": {
                    "receiver_name": "张三",
                    "phone": "13800000001",
                    "province": "上海市",
                    "city": "上海市",
                    "district": "浦东新区",
                    "detail": "花木路 188 号",
                },
                "created_at": now - timedelta(hours=8),
                "updated_at": now - timedelta(hours=2),
            },
            {
                "order_no": "G20260308002",
                "customer_id": "buyer_002",
                "customer_name": "李四",
                "channel": "直播间",
                "status": "SHIPPED",
                "total_amount": 168.00,
                "shipping_fee": 0.00,
                "note": None,
                "items": [
                    {
                        "product_id": "demo_product_2",
                        "sku_id": "PRN-021",
                        "product_name": "园艺修枝剪专业款",
                        "sku_title": "经典黑柄款",
                        "image_url": "/static/uploads/products/demo-pruner.png",
                        "quantity": 1,
                        "unit_price": 168.00,
                    }
                ],
                "payment_info": {
                    "payment_method": "支付宝",
                    "payment_status": "PAID",
                    "transaction_id": "alipay_20260308002",
                    "paid_at": now - timedelta(days=1, hours=1),
                },
                "logistics_info": {
                    "carrier": "顺丰速运",
                    "tracking_no": "SF20260308002",
                    "shipped_at": now - timedelta(hours=10),
                    "delivery_deadline": now + timedelta(days=2),
                },
                "status_history": [
                    {
                        "from_status": None,
                        "to_status": "PROCESSING",
                        "changed_by": "system",
                        "note": "订单创建并付款成功",
                        "changed_at": now - timedelta(days=1, hours=1),
                    },
                    {
                        "from_status": "PROCESSING",
                        "to_status": "SHIPPED",
                        "changed_by": "ops",
                        "note": "仓库已完成出库",
                        "changed_at": now - timedelta(hours=10),
                    },
                ],
                "shipping_address": {
                    "receiver_name": "李四",
                    "phone": "13800000002",
                    "province": "浙江省",
                    "city": "杭州市",
                    "district": "西湖区",
                    "detail": "文三路 88 号",
                },
                "created_at": now - timedelta(days=1, hours=1),
                "updated_at": now - timedelta(hours=10),
            },
            {
                "order_no": "G20260308003",
                "customer_id": "buyer_003",
                "customer_name": "王五",
                "channel": "店铺商品",
                "status": "REFUNDING",
                "total_amount": 45.80,
                "shipping_fee": 0.00,
                "note": "买家发起退款申请",
                "items": [
                    {
                        "product_id": "demo_product_3",
                        "sku_id": "SED-050",
                        "product_name": "育苗营养块 50 粒装",
                        "sku_title": "标准版 50 粒",
                        "image_url": "/static/uploads/products/demo-seed-block.png",
                        "quantity": 2,
                        "unit_price": 22.90,
                    }
                ],
                "payment_info": {
                    "payment_method": "微信支付",
                    "payment_status": "PAID",
                    "transaction_id": "wx_20260308003",
                    "paid_at": now - timedelta(days=2),
                },
                "logistics_info": {
                    "carrier": "中通快递",
                    "tracking_no": "ZT20260308003",
                    "shipped_at": now - timedelta(days=1, hours=6),
                    "delivery_deadline": now + timedelta(days=1),
                },
                "status_history": [
                    {
                        "from_status": None,
                        "to_status": "PROCESSING",
                        "changed_by": "system",
                        "note": "订单创建并付款成功",
                        "changed_at": now - timedelta(days=2),
                    },
                    {
                        "from_status": "PROCESSING",
                        "to_status": "SHIPPED",
                        "changed_by": "ops",
                        "note": "已交由快递揽收",
                        "changed_at": now - timedelta(days=1, hours=6),
                    },
                    {
                        "from_status": "SHIPPED",
                        "to_status": "REFUNDING",
                        "changed_by": "王五",
                        "note": "商品包装破损，申请退款",
                        "changed_at": now - timedelta(hours=12),
                    },
                ],
                "shipping_address": {
                    "receiver_name": "王五",
                    "phone": "13800000003",
                    "province": "江苏省",
                    "city": "南京市",
                    "district": "建邺区",
                    "detail": "园艺大道 3 号",
                },
                "created_at": now - timedelta(days=2),
                "updated_at": now - timedelta(hours=12),
            },
            {
                "order_no": "G20260308004",
                "customer_id": "buyer_004",
                "customer_name": "赵六",
                "channel": "直播间",
                "status": "CANCELLED",
                "total_amount": 128.00,
                "shipping_fee": 6.00,
                "note": "超时未付款自动取消",
                "items": [
                    {
                        "product_id": "demo_product_2",
                        "sku_id": "PRN-021",
                        "product_name": "园艺修枝剪专业款",
                        "sku_title": "经典黑柄款",
                        "image_url": "/static/uploads/products/demo-pruner.png",
                        "quantity": 1,
                        "unit_price": 128.00,
                    }
                ],
                "payment_info": {
                    "payment_method": "支付宝",
                    "payment_status": "UNPAID",
                    "transaction_id": None,
                    "paid_at": None,
                },
                "logistics_info": {
                    "carrier": None,
                    "tracking_no": None,
                    "shipped_at": None,
                    "delivery_deadline": now + timedelta(days=3),
                },
                "status_history": [
                    {
                        "from_status": None,
                        "to_status": "PENDING_PAYMENT",
                        "changed_by": "system",
                        "note": "订单创建等待付款",
                        "changed_at": now - timedelta(days=1, hours=2),
                    },
                    {
                        "from_status": "PENDING_PAYMENT",
                        "to_status": "CANCELLED",
                        "changed_by": "system",
                        "note": "超时未付款自动取消",
                        "changed_at": now - timedelta(days=1),
                    },
                ],
                "shipping_address": {
                    "receiver_name": "赵六",
                    "phone": "13800000004",
                    "province": "广东省",
                    "city": "深圳市",
                    "district": "南山区",
                    "detail": "春苗路 18 号",
                },
                "created_at": now - timedelta(days=1, hours=2),
                "updated_at": now - timedelta(days=1),
            },
            {
                "order_no": "G20260308005",
                "customer_id": "buyer_005",
                "customer_name": "测试买家A",
                "channel": "店铺商品",
                "status": "DELIVERED",
                "total_amount": 86.80,
                "shipping_fee": 0.00,
                "note": "签收后需要短信提醒评价",
                "items": [
                    {
                        "product_id": "demo_product_3",
                        "sku_id": "SED-050",
                        "product_name": "育苗营养块 50 粒装",
                        "sku_title": "标准版 50 粒",
                        "image_url": "/static/uploads/products/demo-seed-block.png",
                        "quantity": 4,
                        "unit_price": 21.70,
                    }
                ],
                "payment_info": {
                    "payment_method": "微信支付",
                    "payment_status": "PAID",
                    "transaction_id": "wx_20260308005",
                    "paid_at": now - timedelta(days=3),
                },
                "logistics_info": {
                    "carrier": "京东物流",
                    "tracking_no": "JD20260308005",
                    "shipped_at": now - timedelta(days=2, hours=6),
                    "delivery_deadline": now - timedelta(days=1),
                },
                "status_history": [
                    {
                        "from_status": None,
                        "to_status": "PROCESSING",
                        "changed_by": "system",
                        "note": "订单创建并付款成功",
                        "changed_at": now - timedelta(days=3),
                    },
                    {
                        "from_status": "PROCESSING",
                        "to_status": "SHIPPED",
                        "changed_by": "ops",
                        "note": "已交由物流配送",
                        "changed_at": now - timedelta(days=2, hours=6),
                    },
                    {
                        "from_status": "SHIPPED",
                        "to_status": "DELIVERED",
                        "changed_by": "system",
                        "note": "物流回传签收完成",
                        "changed_at": now - timedelta(days=1, hours=10),
                    },
                ],
                "shipping_address": {
                    "receiver_name": "测试买家A",
                    "phone": "13800000005",
                    "province": "湖北省",
                    "city": "武汉市",
                    "district": "洪山区",
                    "detail": "花园里 21 栋 1 单元",
                },
                "created_at": now - timedelta(days=3),
                "updated_at": now - timedelta(days=1, hours=10),
            },
        ]

        for document in documents:
            payload = {key: value for key, value in document.items() if key != "created_at"}
            await self.collection.update_one(
                {"order_no": document["order_no"]},
                {
                    "$set": payload,
                    "$setOnInsert": {"created_at": document["created_at"]},
                },
                upsert=True,
            )

    async def update_status(
        self,
        order_id: str,
        from_status: str,
        target_status: str,
        changed_by: str,
        note: str | None,
        logistics_updates: dict[str, Any] | None = None,
    ) -> dict[str, Any] | None:
        if not ObjectId.is_valid(order_id):
            return None
        now = datetime.now(UTC)
        set_payload: dict[str, Any] = {"status": target_status, "updated_at": now}
        if logistics_updates:
            for key, value in logistics_updates.items():
                set_payload[f"logistics_info.{key}"] = value
        return await self.collection.find_one_and_update(
            {"_id": ObjectId(order_id)},
            {
                "$set": set_payload,
                "$push": {
                    "status_history": {
                        "from_status": from_status,
                        "to_status": target_status,
                        "changed_by": changed_by,
                        "note": note,
                        "changed_at": now,
                    }
                },
            },
            return_document=ReturnDocument.AFTER,
        )

    async def _normalize_legacy_orders(self) -> None:
        legacy_status_mapping = {
            "PAID": "PROCESSING",
            "COMPLETED": "DELIVERED",
        }
        async for document in self.collection.find({}):
            updates: dict[str, Any] = {}
            status_value = document.get("status")
            normalized_status = legacy_status_mapping.get(status_value, status_value or "PROCESSING")
            if normalized_status != status_value:
                updates["status"] = normalized_status

            if not document.get("channel"):
                updates["channel"] = "店铺商品"

            if not document.get("payment_info"):
                updates["payment_info"] = {
                    "payment_method": "微信支付",
                    "payment_status": "PAID" if normalized_status != "CANCELLED" else "UNPAID",
                    "transaction_id": None,
                    "paid_at": document.get("created_at"),
                }

            if not document.get("logistics_info"):
                updates["logistics_info"] = {
                    "carrier": None,
                    "tracking_no": None,
                    "shipped_at": None,
                    "delivery_deadline": document.get("created_at", datetime.now(UTC)) + timedelta(days=3),
                }

            shipping_address = document.get("shipping_address") or {}
            normalized_address = {
                "receiver_name": shipping_address.get("receiver_name") or document.get("customer_name") or "测试买家",
                "phone": shipping_address.get("phone") or "13800000000",
                "province": shipping_address.get("province") or "浙江省",
                "city": shipping_address.get("city") or "杭州市",
                "district": shipping_address.get("district") or "西湖区",
                "detail": shipping_address.get("detail") or "默认收货地址 1 号",
            }
            if normalized_address != shipping_address:
                updates["shipping_address"] = normalized_address

            items = document.get("items") or []
            normalized_items = []
            changed_items = False
            for index, item in enumerate(items, start=1):
                normalized_item = {
                    "product_id": item.get("product_id") or f"legacy_product_{index}",
                    "sku_id": item.get("sku_id") or f"LEGACY-SKU-{index}",
                    "product_name": item.get("product_name") or item.get("name") or "历史订单商品",
                    "sku_title": item.get("sku_title") or item.get("title") or "默认规格",
                    "image_url": item.get("image_url"),
                    "quantity": item.get("quantity") or 1,
                    "unit_price": item.get("unit_price") or item.get("price") or 0.01,
                }
                if normalized_item != item:
                    changed_items = True
                normalized_items.append(normalized_item)
            if changed_items:
                updates["items"] = normalized_items

            if not document.get("status_history"):
                updates["status_history"] = [
                    {
                        "from_status": None,
                        "to_status": normalized_status,
                        "changed_by": "system",
                        "note": "旧版订单已自动迁移",
                        "changed_at": document.get("updated_at") or document.get("created_at") or datetime.now(UTC),
                    }
                ]

            if updates:
                updates["updated_at"] = datetime.now(UTC)
                await self.collection.update_one({"_id": document["_id"]}, {"$set": updates})
