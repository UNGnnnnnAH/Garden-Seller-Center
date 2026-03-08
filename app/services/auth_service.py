from fastapi import HTTPException, status

from app.core.security import ROLE_PERMISSION_MAP, create_access_token, verify_password
from app.repositories.rbac_repository import RBACRepository
from app.repositories.user_repository import UserRepository


class AuthService:
    def __init__(self, user_repository: UserRepository, rbac_repository: RBACRepository) -> None:
        self.user_repository = user_repository
        self.rbac_repository = rbac_repository

    async def login(self, username: str, password: str) -> dict:
        await self.user_repository.seed_demo_users()
        await self.rbac_repository.seed_roles(ROLE_PERMISSION_MAP)
        user = await self.user_repository.find_by_username(username)
        if user is None or user.get("status") != "ACTIVE":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password.")

        if not verify_password(password, user.get("password_hash", "")):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password.")

        roles = user.get("roles", [])
        permissions = await self.rbac_repository.get_permissions_for_roles(roles)
        token = create_access_token(
            subject=str(user["_id"]),
            username=user["username"],
            roles=roles,
            permissions=permissions,
        )
        return {
            "access_token": token,
            "username": user["username"],
            "roles": roles,
            "permissions": permissions,
        }
