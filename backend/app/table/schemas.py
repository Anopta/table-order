from datetime import datetime

from pydantic import BaseModel, Field


class TableCreate(BaseModel):
    table_number: int = Field(..., gt=0, examples=[1])
    password: str = Field(..., min_length=8, max_length=72, examples=["tablepass1"])


class TableUpdate(BaseModel):
    table_number: int | None = Field(None, gt=0)
    password: str | None = Field(None, min_length=8, max_length=72)


class TableResponse(BaseModel):
    id: int
    store_id: int
    table_number: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class TableWithSessionResponse(TableResponse):
    active_session_id: int | None = None
    session_started_at: datetime | None = None
    session_total_amount: int = 0


class OrderHistoryResponse(BaseModel):
    id: int
    store_id: int
    table_id: int
    session_id: int
    order_data: dict
    session_started_at: datetime
    session_completed_at: datetime
    created_at: datetime

    model_config = {"from_attributes": True}
