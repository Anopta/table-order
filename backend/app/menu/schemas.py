from datetime import datetime

from pydantic import BaseModel, Field


class CategoryCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=50, examples=["Drinks"])
    display_order: int = Field(0, ge=0, examples=[0])


class CategoryUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=50)
    display_order: int | None = Field(None, ge=0)


class CategoryResponse(BaseModel):
    id: int
    store_id: int
    name: str
    display_order: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class MenuItemCreate(BaseModel):
    category_id: int = Field(..., gt=0)
    name: str = Field(..., min_length=1, max_length=100, examples=["Americano"])
    price: int = Field(..., ge=0, examples=[4500])
    description: str | None = Field(None, max_length=1000)
    image_url: str | None = Field(None, max_length=500)
    display_order: int = Field(0, ge=0)


class MenuItemUpdate(BaseModel):
    category_id: int | None = Field(None, gt=0)
    name: str | None = Field(None, min_length=1, max_length=100)
    price: int | None = Field(None, ge=0)
    description: str | None = Field(None, max_length=1000)
    image_url: str | None = Field(None, max_length=500)
    display_order: int | None = Field(None, ge=0)


class MenuItemResponse(BaseModel):
    id: int
    store_id: int
    category_id: int
    name: str
    price: int
    description: str | None = None
    image_url: str | None = None
    display_order: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ReorderItem(BaseModel):
    item_id: int = Field(..., gt=0)
    display_order: int = Field(..., ge=0)


class ReorderRequest(BaseModel):
    items: list[ReorderItem] = Field(..., min_length=1)


class UploadUrlRequest(BaseModel):
    filename: str = Field(..., min_length=1, max_length=255, examples=["coffee.jpg"])
    content_type: str = Field(..., examples=["image/jpeg"])


class UploadUrlResponse(BaseModel):
    upload_url: str
    image_url: str
