from datetime import datetime

from pydantic import BaseModel, Field


class StoreResponse(BaseModel):
    id: int
    name: str
    address: str | None = None
    phone: str | None = None
    business_hours: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
