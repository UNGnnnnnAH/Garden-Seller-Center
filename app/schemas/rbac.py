from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import TimestampedResponse


class PermissionSchema(BaseModel):
    code: str
    name: str
    description: str | None = None
    group: str | None = None


class RoleSchema(BaseModel):
    name: str
    code: str
    permissions: list[str] = Field(default_factory=list)


class RoleResponseSchema(RoleSchema, TimestampedResponse):
    id: str

    model_config = ConfigDict(from_attributes=True)


class RoleListResponseSchema(BaseModel):
    items: list[RoleResponseSchema]
    total: int


class AssignUserRolesSchema(BaseModel):
    roles: list[str]


class PermissionGroupSchema(BaseModel):
    group: str
    permissions: list[PermissionSchema]


class UpdateRolePermissionsSchema(BaseModel):
    permissions: list[str]
