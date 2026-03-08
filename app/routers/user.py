from fastapi import APIRouter, Depends, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.database import mongo_manager
from app.core.response import ApiResponse, success_response
from app.core.security import require_permissions
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreateSchema, UserListResponseSchema, UserResponseSchema, UserUpdateSchema
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["Users"])


def get_database() -> AsyncIOMotorDatabase:
    return mongo_manager.get_database()


def get_user_service(database: AsyncIOMotorDatabase = Depends(get_database)) -> UserService:
    return UserService(UserRepository(database))


@router.get("", response_model=ApiResponse[UserListResponseSchema], status_code=status.HTTP_200_OK)
async def list_users(
    page: int = 1,
    page_size: int = 20,
    keyword: str | None = None,
    status: str | None = None,
    _: object = Depends(require_permissions("user:view")),
    user_service: UserService = Depends(get_user_service),
) -> ApiResponse[UserListResponseSchema]:
    return success_response(await user_service.list_users(page=page, page_size=page_size, keyword=keyword, status=status))


@router.post("", response_model=ApiResponse[UserResponseSchema], status_code=status.HTTP_201_CREATED)
async def create_user(
    payload: UserCreateSchema,
    _: object = Depends(require_permissions("user:assign_role")),
    user_service: UserService = Depends(get_user_service),
) -> ApiResponse[UserResponseSchema]:
    return success_response(await user_service.create_user(payload), message="User created.")


@router.patch("/{user_id}", response_model=ApiResponse[UserResponseSchema], status_code=status.HTTP_200_OK)
async def update_user(
    user_id: str,
    payload: UserUpdateSchema,
    _: object = Depends(require_permissions("user:assign_role")),
    user_service: UserService = Depends(get_user_service),
) -> ApiResponse[UserResponseSchema]:
    return success_response(await user_service.update_user(user_id, payload), message="User updated.")
