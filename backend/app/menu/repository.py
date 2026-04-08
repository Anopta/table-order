from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Category, MenuItem


class MenuRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    # --- Categories ---

    async def list_categories(self, store_id: int) -> list[Category]:
        result = await self._session.execute(
            select(Category)
            .where(Category.store_id == store_id)
            .order_by(Category.display_order.asc())
        )
        return list(result.scalars().all())

    async def get_category(self, store_id: int, category_id: int) -> Category | None:
        result = await self._session.execute(
            select(Category).where(
                Category.id == category_id, Category.store_id == store_id
            )
        )
        return result.scalar_one_or_none()

    async def get_category_by_name(self, store_id: int, name: str) -> Category | None:
        result = await self._session.execute(
            select(Category).where(
                Category.store_id == store_id, Category.name == name
            )
        )
        return result.scalar_one_or_none()

    async def create_category(self, store_id: int, name: str, display_order: int) -> Category:
        category = Category(store_id=store_id, name=name, display_order=display_order)
        self._session.add(category)
        await self._session.flush()
        return category

    async def update_category(self, category: Category, **kwargs) -> Category:
        for key, value in kwargs.items():
            if value is not None:
                setattr(category, key, value)
        await self._session.flush()
        await self._session.refresh(category)
        return category

    async def delete_category(self, category: Category) -> None:
        await self._session.delete(category)
        await self._session.flush()

    async def count_active_items_in_category(self, category_id: int) -> int:
        result = await self._session.execute(
            select(func.count(MenuItem.id)).where(
                MenuItem.category_id == category_id,
                MenuItem.is_deleted == False,  # noqa: E712
            )
        )
        return result.scalar_one()

    # --- Menu Items ---

    async def list_items(
        self, store_id: int, category_id: int | None = None
    ) -> list[MenuItem]:
        query = select(MenuItem).where(
            MenuItem.store_id == store_id,
            MenuItem.is_deleted == False,  # noqa: E712
        )
        if category_id:
            query = query.where(MenuItem.category_id == category_id)
        query = query.order_by(MenuItem.display_order.asc())
        result = await self._session.execute(query)
        return list(result.scalars().all())

    async def get_item(self, store_id: int, item_id: int) -> MenuItem | None:
        result = await self._session.execute(
            select(MenuItem).where(
                MenuItem.id == item_id,
                MenuItem.store_id == store_id,
                MenuItem.is_deleted == False,  # noqa: E712
            )
        )
        return result.scalar_one_or_none()

    async def get_item_including_deleted(self, store_id: int, item_id: int) -> MenuItem | None:
        result = await self._session.execute(
            select(MenuItem).where(
                MenuItem.id == item_id, MenuItem.store_id == store_id
            )
        )
        return result.scalar_one_or_none()

    async def create_item(self, store_id: int, **kwargs) -> MenuItem:
        item = MenuItem(store_id=store_id, **kwargs)
        self._session.add(item)
        await self._session.flush()
        return item

    async def update_item(self, item: MenuItem, **kwargs) -> MenuItem:
        for key, value in kwargs.items():
            if value is not None:
                setattr(item, key, value)
        await self._session.flush()
        await self._session.refresh(item)
        return item

    async def soft_delete_item(self, item: MenuItem) -> None:
        item.is_deleted = True
        await self._session.flush()

    async def batch_update_order(self, store_id: int, items: list[dict]) -> None:
        for item_data in items:
            await self._session.execute(
                update(MenuItem)
                .where(
                    MenuItem.id == item_data["item_id"],
                    MenuItem.store_id == store_id,
                    MenuItem.is_deleted == False,  # noqa: E712
                )
                .values(display_order=item_data["display_order"])
            )
        await self._session.flush()
