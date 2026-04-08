from app.common.exceptions import ConflictError, NotFoundError
from app.common.s3 import generate_presigned_upload_url
from app.menu.repository import MenuRepository
from app.menu.schemas import (
    CategoryCreate,
    CategoryUpdate,
    MenuItemCreate,
    MenuItemUpdate,
    ReorderRequest,
    UploadUrlRequest,
)


class MenuService:
    def __init__(self, repo: MenuRepository):
        self._repo = repo

    # --- Categories ---

    async def list_categories(self, store_id: int):
        return await self._repo.list_categories(store_id)

    async def create_category(self, store_id: int, data: CategoryCreate):
        existing = await self._repo.get_category_by_name(store_id, data.name)
        if existing:
            raise ConflictError("Category name already exists")
        return await self._repo.create_category(
            store_id, data.name, data.display_order
        )

    async def update_category(self, store_id: int, category_id: int, data: CategoryUpdate):
        category = await self._repo.get_category(store_id, category_id)
        if not category:
            raise NotFoundError("Category not found")
        if data.name and data.name != category.name:
            dup = await self._repo.get_category_by_name(store_id, data.name)
            if dup:
                raise ConflictError("Category name already exists")
        return await self._repo.update_category(
            category, **data.model_dump(exclude_unset=True)
        )

    async def delete_category(self, store_id: int, category_id: int) -> None:
        category = await self._repo.get_category(store_id, category_id)
        if not category:
            raise NotFoundError("Category not found")
        active_count = await self._repo.count_active_items_in_category(category_id)
        if active_count > 0:
            raise ConflictError("Cannot delete category with active menu items")
        await self._repo.delete_category(category)

    # --- Menu Items ---

    async def list_items(self, store_id: int, category_id: int | None = None):
        return await self._repo.list_items(store_id, category_id)

    async def create_item(self, store_id: int, data: MenuItemCreate):
        category = await self._repo.get_category(store_id, data.category_id)
        if not category:
            raise NotFoundError("Category not found")
        return await self._repo.create_item(
            store_id, **data.model_dump()
        )

    async def update_item(self, store_id: int, item_id: int, data: MenuItemUpdate):
        item = await self._repo.get_item(store_id, item_id)
        if not item:
            raise NotFoundError("Menu item not found")
        if data.category_id and data.category_id != item.category_id:
            category = await self._repo.get_category(store_id, data.category_id)
            if not category:
                raise NotFoundError("Category not found")
        return await self._repo.update_item(
            item, **data.model_dump(exclude_unset=True)
        )

    async def delete_item(self, store_id: int, item_id: int) -> None:
        item = await self._repo.get_item(store_id, item_id)
        if not item:
            raise NotFoundError("Menu item not found")
        await self._repo.soft_delete_item(item)

    async def reorder_items(self, store_id: int, data: ReorderRequest) -> None:
        items = [{"item_id": i.item_id, "display_order": i.display_order} for i in data.items]
        await self._repo.batch_update_order(store_id, items)

    async def generate_upload_url(self, store_id: int, data: UploadUrlRequest):
        return await generate_presigned_upload_url(
            store_id, data.filename, data.content_type
        )
