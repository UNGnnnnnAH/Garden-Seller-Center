from fastapi import APIRouter, Depends, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from pydantic import BaseModel, Field

from app.core.database import mongo_manager
from app.core.response import ApiResponse, success_response
from app.repositories.rbac_repository import RBACRepository
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Auth"])


class LoginRequestSchema(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6, max_length=50)


class LoginResponseSchema(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: str
    roles: list[str]
    permissions: list[str]


def get_database() -> AsyncIOMotorDatabase:
    return mongo_manager.get_database()


def get_auth_service(database: AsyncIOMotorDatabase = Depends(get_database)) -> AuthService:
    return AuthService(UserRepository(database), RBACRepository(database))


@router.post(
    "/login",
    response_model=ApiResponse[LoginResponseSchema],
    status_code=status.HTTP_200_OK,
    summary="Back-office login",
)
async def login(
    payload: LoginRequestSchema,
    auth_service: AuthService = Depends(get_auth_service),
) -> ApiResponse[LoginResponseSchema]:
    result = await auth_service.login(payload.username, payload.password)
    return success_response(LoginResponseSchema.model_validate(result), message="Login successful.")
