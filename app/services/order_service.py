from datetime import UTC, datetime, timedelta
from decimal import Decimal
from uuid import uuid4

from fastapi import HTTPException, status

from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository
from app.schemas.order import (
    BulkShipOrderSchema,
    OrderCreateSchema,
    OrderListResponseSchema,
    OrderResponseSchema,
    OrderStatus,
    OrderStatusUpdateSchema,
)


class OrderService:
    def __init__(self, order_repository: OrderRepository, product_repository: ProductRepository | None = None) -> None:
        self.order_repository = order_repository
        self.product_repository = product_repository

    async def list_orders(self, page: int = 1, page_size: int = 20, keyword: str | None = None, status: str | None = None) -> OrderListResponseSchema:
        await self.order_repository.seed_demo_orders()
        normalized_page_size = min(max(page_size, 1), 100)
        skip = (max(page, 1) - 1) * normalized_page_size
        items, total = await self.order_repository.list_orders(skip=skip, limit=normalized_page_size, keyword=keyword, status=status)
        return OrderListResponseSchema(items=[self._serialize(item) for item in items], total=total)

    async def get_order_by_id(self, order_id: str) -> OrderResponseSchema:
        await self.order_repository.seed_demo_orders()
        document = await self.order_repository.find_by_id(order_id)
        if document is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found.")
        return self._serialize(document)

    async def create_order(self, payload: OrderCreateSchema) -> OrderResponseSchema:
        if self.product_repository is None:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Product repository not configured.")

        now = datetime.now(UTC)
        total_amount = Decimal("0.00")
        order_items: list[dict] = []

        for item in payload.items:
            product = await self.product_repository.find_by_id(item.product_id)
            if product is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Product not found: {item.product_id}")
            sku = next((sku for sku in product.get("skus", []) if sku.get("sku_id") == item.sku_id), None)
            if sku is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"SKU not found: {item.sku_id}")
            inventory = sku.get("inventory", {})
            if inventory.get("quantity", 0) < item.quantity:
                raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"Insufficient inventory for SKU {item.sku_id}")

            unit_price = Decimal(str(sku.get("discount_price") or sku["price"]))
            total_amount += unit_price * item.quantity
            order_items.append(
                {
                    "product_id": item.product_id,
                    "sku_id": item.sku_id,
                    "product_name": product["name"],
                    "sku_title": sku["title"],
                    "image_url": sku.get("image_url") or (product.get("medias", [{}])[0].get("url") if product.get("medias") else None),
                    "quantity": item.quantity,
                    "unit_price": float(unit_price),
                }
            )

        for item in payload.items:
            updated = await self.product_repository.deduct_inventory(item.product_id, item.sku_id, item.quantity)
            if updated is None:
                raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"Failed to deduct inventory for {item.sku_id}")

        order_document = {
            "order_no": f"G{datetime.now(UTC).strftime('%Y%m%d%H%M%S')}{str(uuid4().int)[:4]}",
            "customer_id": payload.customer_id,
            "customer_name": payload.customer_name,
            "channel": payload.channel,
            "status": OrderStatus.PROCESSING.value,
            "total_amount": float(total_amount),
            "shipping_fee": 0.0,
            "note": payload.note,
            "items": order_items,
            "shipping_address": payload.shipping_address.model_dump(mode="python"),
            "payment_info": {
                "payment_method": payload.payment_method,
                "payment_status": "PAID",
                "transaction_id": f"txn_{uuid4().hex[:10]}",
                "paid_at": now,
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
                    "to_status": OrderStatus.PROCESSING.value,
                    "changed_by": payload.customer_name,
                    "note": "管理后台创建订单",
                    "changed_at": now,
                }
            ],
            "created_at": now,
            "updated_at": now,
        }
        created = await self.order_repository.create(order_document)
        return self._serialize(created)

    async def update_status(self, order_id: str, payload: OrderStatusUpdateSchema, changed_by: str) -> OrderResponseSchema:
        current = await self.order_repository.find_by_id(order_id)
        if current is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found.")

        current_status = OrderStatus(current["status"])
        self._validate_transition(current_status, payload.target_status)
        logistics_updates = self._build_logistics_updates(current_status, payload)
        updated = await self.order_repository.update_status(
            order_id=order_id,
            from_status=current["status"],
            target_status=payload.target_status.value,
            changed_by=changed_by,
            note=payload.note,
            logistics_updates=logistics_updates,
        )
        if updated is None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Failed to update order status.")
        return self._serialize(updated)

    async def bulk_ship_orders(self, payload: BulkShipOrderSchema, changed_by: str) -> dict:
        await self.order_repository.seed_demo_orders()
        shipped_count = 0
        for index, order_id in enumerate(payload.order_ids, start=1):
            current = await self.order_repository.find_by_id(order_id)
            if current is None:
                continue
            current_status = OrderStatus(current["status"])
            self._validate_transition(current_status, OrderStatus.SHIPPED)
            await self.order_repository.update_status(
                order_id=order_id,
                from_status=current["status"],
                target_status=OrderStatus.SHIPPED.value,
                changed_by=changed_by,
                note=payload.note or "批量发货",
                logistics_updates={
                    "carrier": payload.carrier,
                    "tracking_no": f"{payload.carrier[:2].upper()}{datetime.now(UTC).strftime('%Y%m%d')}{index:04d}",
                    "shipped_at": datetime.now(UTC),
                },
            )
            shipped_count += 1
        return {"shipped_count": shipped_count, "carrier": payload.carrier}

    def _build_logistics_updates(self, current_status: OrderStatus, payload: OrderStatusUpdateSchema) -> dict | None:
        if payload.target_status != OrderStatus.SHIPPED:
            return None
        carrier = payload.carrier or "默认物流"
        tracking_no = payload.tracking_no or f"AUTO{datetime.now(UTC).strftime('%Y%m%d%H%M%S')}"
        return {
            "carrier": carrier,
            "tracking_no": tracking_no,
            "shipped_at": datetime.now(UTC),
        }

    def _validate_transition(self, current: OrderStatus, target: OrderStatus) -> None:
        allowed = {
            OrderStatus.PENDING_PAYMENT: {OrderStatus.PROCESSING, OrderStatus.CANCELLED},
            OrderStatus.PROCESSING: {OrderStatus.SHIPPED, OrderStatus.CANCELLED, OrderStatus.REFUNDING},
            OrderStatus.SHIPPED: {OrderStatus.DELIVERED, OrderStatus.REFUNDING},
            OrderStatus.DELIVERED: set(),
            OrderStatus.CANCELLED: set(),
            OrderStatus.REFUNDING: set(),
        }
        if target == current:
            return
        if target not in allowed[current]:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Invalid order status transition: {current.value} -> {target.value}",
            )

    def _serialize(self, document: dict) -> OrderResponseSchema:
        payload = {**document, "id": str(document["_id"])}
        if payload.get("status") == "COMPLETED":
            payload["status"] = OrderStatus.DELIVERED.value
        if payload.get("status") == "PAID":
            payload["status"] = OrderStatus.PROCESSING.value
        payload.setdefault("channel", "店铺商品")
        payload.setdefault("logistics_info", {"carrier": None, "tracking_no": None, "shipped_at": None, "delivery_deadline": None})
        payload.setdefault(
            "payment_info",
            {"payment_method": "微信支付", "payment_status": "PAID", "transaction_id": None, "paid_at": payload.get("created_at")},
        )
        payload.setdefault(
            "shipping_address",
            {
                "receiver_name": payload.get("customer_name", "测试买家"),
                "phone": "13800000000",
                "province": "浙江省",
                "city": "杭州市",
                "district": "西湖区",
                "detail": "默认收货地址 1 号",
            },
        )
        payload.setdefault("status_history", [])
        payload.pop("_id", None)
        return OrderResponseSchema.model_validate(payload)
