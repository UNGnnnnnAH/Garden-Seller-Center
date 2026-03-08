from fastapi import HTTPException, status

from app.core.security import ROLE_PERMISSION_MAP
from app.repositories.rbac_repository import RBACRepository
from app.schemas.rbac import (
    AssignUserRolesSchema,
    PermissionGroupSchema,
    PermissionSchema,
    RoleListResponseSchema,
    RoleResponseSchema,
    UpdateRolePermissionsSchema,
)


class RBACService:
    def __init__(self, repository: RBACRepository) -> None:
        self.repository = repository

    async def list_roles(self) -> RoleListResponseSchema:
        await self.repository.seed_roles(ROLE_PERMISSION_MAP)
        items, total = await self.repository.list_roles()
        return RoleListResponseSchema(items=[self._serialize_role(item) for item in items], total=total)

    async def assign_user_roles(self, user_id: str, payload: AssignUserRolesSchema) -> dict:
        updated = await self.repository.assign_roles_to_user(user_id, payload.roles)
        if updated is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
        return {"user_id": user_id, "roles": payload.roles}

    async def list_permission_groups(self) -> list[PermissionGroupSchema]:
        groups: dict[str, list[PermissionSchema]] = {}
        for role_code, permissions in ROLE_PERMISSION_MAP.items():
            for permission_code in permissions:
                group = permission_code.split(":")[0]
                groups.setdefault(group, [])
                if permission_code not in [item.code for item in groups[group]]:
                    groups[group].append(
                        PermissionSchema(
                            code=permission_code,
                            name=permission_code,
                            description=f"{role_code} 可使用的权限",
                            group=group,
                        )
                    )
        return [PermissionGroupSchema(group=group, permissions=items) for group, items in sorted(groups.items())]

    async def update_role_permissions(self, role_code: str, payload: UpdateRolePermissionsSchema) -> RoleResponseSchema:
        await self.repository.seed_roles(ROLE_PERMISSION_MAP)
        updated = await self.repository.update_role_permissions(role_code, payload.permissions)
        if updated is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found.")
        return self._serialize_role(updated)

    def _serialize_role(self, document: dict) -> RoleResponseSchema:
        payload = {**document, "id": str(document["_id"])}
        payload.pop("_id", None)
        return RoleResponseSchema.model_validate(payload)
