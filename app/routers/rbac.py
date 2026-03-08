from fastapi import APIRouter, Depends, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.database import mongo_manager
from app.core.response import ApiResponse, success_response
from app.core.security import require_permissions
from app.repositories.rbac_repository import RBACRepository
from app.schemas.rbac import AssignUserRolesSchema, PermissionGroupSchema, RoleListResponseSchema, RoleResponseSchema, UpdateRolePermissionsSchema
from app.services.rbac_service import RBACService

router = APIRouter(prefix="/rbac", tags=["RBAC"])


def get_database() -> AsyncIOMotorDatabase:
    return mongo_manager.get_database()


def get_rbac_service(database: AsyncIOMotorDatabase = Depends(get_database)) -> RBACService:
    return RBACService(RBACRepository(database))


@router.get("/roles", response_model=ApiResponse[RoleListResponseSchema], status_code=status.HTTP_200_OK)
async def list_roles(
    _: object = Depends(require_permissions("role:view")),
    service: RBACService = Depends(get_rbac_service),
) -> ApiResponse[RoleListResponseSchema]:
    return success_response(await service.list_roles())


@router.put("/users/{user_id}/roles", response_model=ApiResponse[dict], status_code=status.HTTP_200_OK)
async def assign_user_roles(
    user_id: str,
    payload: AssignUserRolesSchema,
    _: object = Depends(require_permissions("user:assign_role")),
    service: RBACService = Depends(get_rbac_service),
) -> ApiResponse[dict]:
    return success_response(await service.assign_user_roles(user_id, payload), message="User roles updated.")


@router.get("/permissions/groups", response_model=ApiResponse[list[PermissionGroupSchema]], status_code=status.HTTP_200_OK)
async def list_permission_groups(
    _: object = Depends(require_permissions("role:view")),
    service: RBACService = Depends(get_rbac_service),
) -> ApiResponse[list[PermissionGroupSchema]]:
    return success_response(await service.list_permission_groups())


@router.put("/roles/{role_code}/permissions", response_model=ApiResponse[RoleResponseSchema], status_code=status.HTTP_200_OK)
async def update_role_permissions(
    role_code: str,
    payload: UpdateRolePermissionsSchema,
    _: object = Depends(require_permissions("role:edit")),
    service: RBACService = Depends(get_rbac_service),
) -> ApiResponse[RoleResponseSchema]:
    return success_response(await service.update_role_permissions(role_code, payload), message="Role permissions updated.")
