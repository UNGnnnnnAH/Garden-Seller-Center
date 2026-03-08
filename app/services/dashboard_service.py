from app.repositories.dashboard_repository import DashboardRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.user_repository import UserRepository
from app.schemas.user import DashboardOverviewSchema


class DashboardService:
    def __init__(
        self,
        dashboard_repository: DashboardRepository,
        user_repository: UserRepository,
        order_repository: OrderRepository,
    ) -> None:
        self.dashboard_repository = dashboard_repository
        self.user_repository = user_repository
        self.order_repository = order_repository

    async def get_overview(self) -> DashboardOverviewSchema:
        await self.user_repository.seed_demo_users()
        await self.order_repository.seed_demo_orders()
        overview = await self.dashboard_repository.build_overview()
        return DashboardOverviewSchema.model_validate(overview)
