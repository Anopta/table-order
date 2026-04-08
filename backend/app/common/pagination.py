from pydantic import BaseModel, Field


class PaginationParams(BaseModel):
    cursor: int | None = Field(None, description="Last item ID from previous page", ge=1)
    limit: int = Field(20, description="Number of items per page", ge=1, le=100)


class PaginatedResponse(BaseModel):
    items: list = Field(default_factory=list)
    next_cursor: int | None = Field(None, description="Cursor for next page, null if last page")
