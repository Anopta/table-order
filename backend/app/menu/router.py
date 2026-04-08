import os
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, Query, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.dependencies import TokenPayload, require_role, verify_store_access
from app.database import get_db_session
from app.menu.repository import MenuRepository
from app.menu.schemas import (
    CategoryCreate,
    CategoryResponse,
    CategoryUpdate,
    MenuItemCreate,
    MenuItemResponse,
    MenuItemUpdate,
    ReorderRequest,
    UploadUrlRequest,
    UploadUrlResponse,
)
from app.menu.service import MenuService

router = APIRouter(prefix="/api/stores/{store_id}/menu", tags=["Menu"])


async def _get_menu_service(
    session: AsyncSession = Depends(get_db_session),
) -> MenuService:
    return MenuService(MenuRepository(session))


# --- Categories ---

@router.get(
    "/categories",
    response_model=list[CategoryResponse],
    summary="List categories",
)
async def list_categories(
    store_id: int,
    _user: TokenPayload = Depends(require_role(["admin", "tablet"])),
    _access: TokenPayload = Depends(verify_store_access),
    service: MenuService = Depends(_get_menu_service),
):
    categories = await service.list_categories(store_id)
    return [CategoryResponse.model_validate(c) for c in categories]


@router.post(
    "/categories",
    response_model=CategoryResponse,
    status_code=201,
    summary="Create category",
)
async def create_category(
    store_id: int,
    body: CategoryCreate,
    _user: TokenPayload = Depends(require_role(["admin"])),
    _access: TokenPayload = Depends(verify_store_access),
    service: MenuService = Depends(_get_menu_service),
):
    category = await service.create_category(store_id, body)
    return CategoryResponse.model_validate(category)


@router.put(
    "/categories/{category_id}",
    response_model=CategoryResponse,
    summary="Update category",
)
async def update_category(
    store_id: int,
    category_id: int,
    body: CategoryUpdate,
    _user: TokenPayload = Depends(require_role(["admin"])),
    _access: TokenPayload = Depends(verify_store_access),
    service: MenuService = Depends(_get_menu_service),
):
    category = await service.update_category(store_id, category_id, body)
    return CategoryResponse.model_validate(category)


@router.delete(
    "/categories/{category_id}",
    status_code=204,
    summary="Delete category",
)
async def delete_category(
    store_id: int,
    category_id: int,
    _user: TokenPayload = Depends(require_role(["admin"])),
    _access: TokenPayload = Depends(verify_store_access),
    service: MenuService = Depends(_get_menu_service),
):
    await service.delete_category(store_id, category_id)


# --- Menu Items ---

@router.get(
    "/items",
    response_model=list[MenuItemResponse],
    summary="List menu items",
)
async def list_items(
    store_id: int,
    category_id: int | None = Query(None, gt=0),
    _user: TokenPayload = Depends(require_role(["admin", "tablet"])),
    _access: TokenPayload = Depends(verify_store_access),
    service: MenuService = Depends(_get_menu_service),
):
    items = await service.list_items(store_id, category_id)
    return [MenuItemResponse.model_validate(i) for i in items]


@router.post(
    "/items",
    response_model=MenuItemResponse,
    status_code=201,
    summary="Create menu item",
)
async def create_item(
    store_id: int,
    body: MenuItemCreate,
    _user: TokenPayload = Depends(require_role(["admin"])),
    _access: TokenPayload = Depends(verify_store_access),
    service: MenuService = Depends(_get_menu_service),
):
    item = await service.create_item(store_id, body)
    return MenuItemResponse.model_validate(item)


@router.put(
    "/items/{item_id}",
    response_model=MenuItemResponse,
    summary="Update menu item",
)
async def update_item(
    store_id: int,
    item_id: int,
    body: MenuItemUpdate,
    _user: TokenPayload = Depends(require_role(["admin"])),
    _access: TokenPayload = Depends(verify_store_access),
    service: MenuService = Depends(_get_menu_service),
):
    item = await service.update_item(store_id, item_id, body)
    return MenuItemResponse.model_validate(item)


@router.delete(
    "/items/{item_id}",
    status_code=204,
    summary="Delete menu item (soft-delete)",
)
async def delete_item(
    store_id: int,
    item_id: int,
    _user: TokenPayload = Depends(require_role(["admin"])),
    _access: TokenPayload = Depends(verify_store_access),
    service: MenuService = Depends(_get_menu_service),
):
    await service.delete_item(store_id, item_id)


@router.put(
    "/items/reorder",
    status_code=204,
    summary="Reorder menu items",
)
async def reorder_items(
    store_id: int,
    body: ReorderRequest,
    _user: TokenPayload = Depends(require_role(["admin"])),
    _access: TokenPayload = Depends(verify_store_access),
    service: MenuService = Depends(_get_menu_service),
):
    await service.reorder_items(store_id, body)


@router.post(
    "/upload-url",
    response_model=UploadUrlResponse,
    summary="Generate S3 pre-signed upload URL",
)
async def generate_upload_url(
    store_id: int,
    body: UploadUrlRequest,
    _user: TokenPayload = Depends(require_role(["admin"])),
    _access: TokenPayload = Depends(verify_store_access),
    service: MenuService = Depends(_get_menu_service),
):
    result = await service.generate_upload_url(store_id, body)
    return UploadUrlResponse(**result)


@router.post(
    "/upload",
    summary="Upload image file directly (development)",
    description="Upload a menu image file directly to the server. For development use.",
)
async def upload_image(
    store_id: int,
    file: UploadFile = File(...),
    _user: TokenPayload = Depends(require_role(["admin"])),
    _access: TokenPayload = Depends(verify_store_access),
):
    uploads_dir = Path(__file__).resolve().parent.parent.parent / "uploads"
    uploads_dir.mkdir(exist_ok=True)
    ext = file.filename.rsplit(".", 1)[-1].lower() if file.filename and "." in file.filename else "jpg"
    filename = f"{store_id}_{uuid.uuid4()}.{ext}"
    file_path = uploads_dir / filename
    content = await file.read()
    file_path.write_bytes(content)
    image_url = f"/uploads/{filename}"
    return {"image_url": image_url}
