from datetime import UTC, datetime, timedelta
import hashlib
import hmac
from typing import Any

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

from app.core.config import get_settings


bearer_scheme = HTTPBearer(auto_error=True)


class TokenPayload(BaseModel):
    """Normalized JWT payload used by the authorization layer."""

    sub: str
    username: str
    roles: list[str]
    permissions: list[str]
    exp: int


class CurrentUser(BaseModel):
    """Authenticated user context injected into routers and services."""

    user_id: str
    username: str
    roles: list[str]
    permissions: list[str]


ROLE_PERMISSION_MAP: dict[str, list[str]] = {
    "admin": [
        "dashboard:view",
        "product:view",
        "product:create",
        "product:edit",
        "product:publish",
        "order:view",
        "order:edit",
        "logistics:view",
        "logistics:edit",
        "marketing:view",
        "marketing:edit",
        "support:view",
        "support:reply",
        "analytics:view",
        "store:view",
        "store:edit",
        "settings:view",
        "settings:edit",
        "user:view",
        "user:assign_role",
        "role:view",
        "role:edit",
        "coupon:view",
        "coupon:create",
        "coupon:edit",
        "pricing:adjust",
    ],
    "catalog_manager": ["product:view", "product:create", "product:edit", "product:publish"],
    "pricing_manager": ["pricing:adjust", "product:view"],
    "customer_service": ["order:view", "user:view", "support:view", "support:reply"],
    "agent": ["pricing:adjust"],
    "ops": [
        "dashboard:view",
        "order:view",
        "order:edit",
        "product:view",
        "logistics:view",
        "marketing:view",
        "analytics:view",
        "store:view",
        "settings:view",
    ],
}


def expand_permissions(roles: list[str]) -> list[str]:
    permissions: set[str] = set()
    for role in roles:
        permissions.update(ROLE_PERMISSION_MAP.get(role, []))
    return sorted(permissions)


def hash_password(password: str) -> str:
    settings = get_settings()
    salted = f"{settings.jwt_secret_key}:{password}".encode("utf-8")
    return hashlib.sha256(salted).hexdigest()


def verify_password(password: str, password_hash: str) -> bool:
    return hmac.compare_digest(hash_password(password), password_hash)


def create_access_token(
    subject: str,
    username: str,
    roles: list[str],
    expires_minutes: int = 120,
    permissions: list[str] | None = None,
) -> str:
    """Create a signed JWT token for back-office users."""

    settings = get_settings()
    expire_at = datetime.now(UTC) + timedelta(minutes=expires_minutes)
    payload: dict[str, Any] = {
        "sub": subject,
        "username": username,
        "roles": roles,
        "permissions": permissions or expand_permissions(roles),
        "exp": int(expire_at.timestamp()),
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> CurrentUser:
    """Decode JWT and convert it into a typed authenticated user object."""

    settings = get_settings()
    token = credentials.credentials
    try:
        payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
        token_payload = TokenPayload.model_validate(payload)
    except (jwt.PyJWTError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token.",
        ) from exc

    return CurrentUser(
        user_id=token_payload.sub,
        username=token_payload.username,
        roles=token_payload.roles,
        permissions=token_payload.permissions,
    )


def require_roles(*allowed_roles: str):
    """Return a dependency that checks whether the current user has any required role."""

    async def role_checker(current_user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
        if not any(role in current_user.roles for role in allowed_roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action.",
            )
        return current_user

    return role_checker


def require_permissions(*required_permissions: str):
    async def permission_checker(current_user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
        if not all(permission in current_user.permissions for permission in required_permissions):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have required permissions.",
            )
        return current_user

    return permission_checker
