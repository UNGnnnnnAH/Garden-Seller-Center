from fastapi import APIRouter, Depends, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.database import mongo_manager
from app.core.response import ApiResponse, success_response
from app.core.security import CurrentUser, require_permissions
from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository
from app.schemas.order import BulkShipOrderSchema, OrderCreateSchema, OrderListResponseSchema, OrderResponseSchema, OrderStatusUpdateSchema
from app.services.order_service import OrderService

router = APIRouter(prefix="/orders", tags=["Orders"])


def get_database() -> AsyncIOMotorDatabase:
    return mongo_manager.get_database()


def get_order_service(database: AsyncIOMotorDatabase = Depends(get_database)) -> OrderService:
    return OrderService(OrderRepository(database), ProductRepository(database))


@router.get("", response_model=ApiResponse[OrderListResponseSchema], status_code=status.HTTP_200_OK)
async def list_orders(
    page: int = 1,
    page_size: int = 20,
    keyword: str | None = None,
    status: str | None = None,
    _: CurrentUser = Depends(require_permissions("order:view")),
    order_service: OrderService = Depends(get_order_service),
) -> ApiResponse[OrderListResponseSchema]:
    return success_response(await order_service.list_orders(page=page, page_size=page_size, keyword=keyword, status=status))


@router.post("", response_model=ApiResponse[OrderResponseSchema], status_code=status.HTTP_201_CREATED)
async def create_order(
    payload: OrderCreateSchema,
    _: object = Depends(require_permissions("order:edit")),
    order_service: OrderService = Depends(get_order_service),
) -> ApiResponse[OrderResponseSchema]:
    return success_response(await order_service.create_order(payload), message="Order created.")


@router.get("/{order_id}", response_model=ApiResponse[OrderResponseSchema], status_code=status.HTTP_200_OK)
async def get_order_detail(
    order_id: str,
    _: CurrentUser = Depends(require_permissions("order:view")),
    order_service: OrderService = Depends(get_order_service),
) -> ApiResponse[OrderResponseSchema]:
    return success_response(await order_service.get_order_by_id(order_id))


@router.put("/{order_id}/status", response_model=ApiResponse[OrderResponseSchema], status_code=status.HTTP_200_OK)
async def update_order_status(
    order_id: str,
    payload: OrderStatusUpdateSchema,
    current_user: CurrentUser = Depends(require_permissions("order:edit")),
    order_service: OrderService = Depends(get_order_service),
) -> ApiResponse[OrderResponseSchema]:
    return success_response(
        await order_service.update_status(order_id, payload, changed_by=current_user.username),
        message="Order status updated.",
    )


@router.post("/bulk-ship", response_model=ApiResponse[dict], status_code=status.HTTP_200_OK)
async def bulk_ship_orders(
    payload: BulkShipOrderSchema,
    current_user: CurrentUser = Depends(require_permissions("order:edit")),
    order_service: OrderService = Depends(get_order_service),
) -> ApiResponse[dict]:
    return success_response(
        await order_service.bulk_ship_orders(payload, changed_by=current_user.username),
        message="Orders shipped in batch.",
    )
