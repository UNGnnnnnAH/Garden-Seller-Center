from fastapi import APIRouter, Depends, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.database import mongo_manager
from app.core.response import ApiResponse, success_response
from app.core.security import CurrentUser, require_roles
from app.repositories.dashboard_repository import DashboardRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.user_repository import UserRepository
from app.schemas.user import DashboardOverviewSchema
from app.services.dashboard_service import DashboardService

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


def get_database() -> AsyncIOMotorDatabase:
    return mongo_manager.get_database()


def get_dashboard_service(database: AsyncIOMotorDatabase = Depends(get_database)) -> DashboardService:
    return DashboardService(
        DashboardRepository(database),
        UserRepository(database),
        OrderRepository(database),
    )


@router.get("/overview", response_model=ApiResponse[DashboardOverviewSchema], status_code=status.HTTP_200_OK)
async def get_dashboard_overview(
    _: CurrentUser = Depends(require_roles("admin", "ops")),
    dashboard_service: DashboardService = Depends(get_dashboard_service),
) -> ApiResponse[DashboardOverviewSchema]:
    return success_response(await dashboard_service.get_overview())
