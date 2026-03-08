from typing import Any, Generic, TypeVar

from pydantic import BaseModel, ConfigDict

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    """Standard JSON response envelope for every endpoint."""

    code: int = 0
    message: str = "success"
    data: T | None = None

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "code": 0,
                "message": "success",
                "data": {},
            }
        }
    )


def success_response(data: Any = None, message: str = "success") -> ApiResponse[Any]:
    return ApiResponse(code=0, message=message, data=data)
