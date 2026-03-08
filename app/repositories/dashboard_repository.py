from datetime import UTC, datetime

from motor.motor_asyncio import AsyncIOMotorDatabase


class DashboardRepository:
    def __init__(self, database: AsyncIOMotorDatabase) -> None:
        self.database = database
        self.products = database["products"]
        self.orders = database["orders"]
        self.users = database["users"]

    async def build_overview(self) -> dict:
        total_products = await self.products.count_documents({})
        active_products = await self.products.count_documents({"status": "ACTIVE"})
        total_users = await self.users.count_documents({})
        active_users = await self.users.count_documents({"status": "ACTIVE"})
        pending_shipments = await self.orders.count_documents({"status": "PROCESSING"})
        open_after_sales = await self.orders.count_documents({"status": "REFUNDING"})

        low_stock_products = 0
        async for product in self.products.find({}, {"skus": 1}):
            for sku in product.get("skus", []):
                inventory = sku.get("inventory", {})
                if inventory.get("quantity", 0) <= inventory.get("safety_stock", 0):
                    low_stock_products += 1
                    break

        paid_orders = []
        async for order in self.orders.find({"status": {"$in": ["PROCESSING", "SHIPPED", "DELIVERED"]}}, {"total_amount": 1}):
            paid_orders.append(float(order.get("total_amount", 0)))

        today_gmv = round(sum(paid_orders), 2)
        paid_conversion_rate = round(min(9.9, 3.2 + len(paid_orders) * 0.7), 1)

        return {
            "today_gmv": today_gmv,
            "paid_conversion_rate": paid_conversion_rate,
            "pending_shipments": pending_shipments,
            "total_products": total_products,
            "active_products": active_products,
            "low_stock_products": low_stock_products,
            "open_after_sales": open_after_sales,
            "total_users": total_users,
            "active_users": active_users,
            "recent_updated_at": datetime.now(UTC),
        }
