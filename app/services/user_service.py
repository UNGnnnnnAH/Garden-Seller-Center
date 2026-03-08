from fastapi import HTTPException, status

from app.core.security import hash_password
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreateSchema, UserListResponseSchema, UserResponseSchema, UserUpdateSchema


class UserService:
    def __init__(self, user_repository: UserRepository) -> None:
        self.user_repository = user_repository

    async def list_users(self, page: int = 1, page_size: int = 20, keyword: str | None = None, status: str | None = None) -> UserListResponseSchema:
        await self.user_repository.seed_demo_users()
        normalized_page = max(page, 1)
        normalized_page_size = min(max(page_size, 1), 100)
        skip = (normalized_page - 1) * normalized_page_size
        items, total = await self.user_repository.list_users(skip=skip, limit=normalized_page_size, keyword=keyword, status=status)
        return UserListResponseSchema(
            items=[self._serialize(item) for item in items],
            total=total,
        )

    async def create_user(self, payload: UserCreateSchema) -> UserResponseSchema:
        document = payload.model_dump(mode="python")
        document["password_hash"] = hash_password(document.pop("password"))
        created = await self.user_repository.create(document)
        return self._serialize(created)

    async def update_user(self, user_id: str, payload: UserUpdateSchema) -> UserResponseSchema:
        updates = {key: value for key, value in payload.model_dump(mode="python").items() if value is not None}
        if "password" in updates:
            updates["password_hash"] = hash_password(updates.pop("password"))
        updated = await self.user_repository.update(user_id, updates)
        if updated is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
        return self._serialize(updated)

    def _serialize(self, document: dict) -> UserResponseSchema:
        payload = {**document, "id": str(document["_id"])}
        payload.pop("_id", None)
        return UserResponseSchema.model_validate(payload)
