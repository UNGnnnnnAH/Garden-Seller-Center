from datetime import datetime

from pydantic import BaseModel, ConfigDict


class TimestampedResponse(BaseModel):
    """Shared timestamp fields for response models."""

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
