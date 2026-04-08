import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.exceptions import ConflictError, NotFoundError
from app.menu.repository import MenuRepository
from app.menu.schemas import CategoryCreate, MenuItemCreate
from app.menu.service import MenuService
from app.models import Category, Store


@pytest.mark.asyncio
async def test_create_category(db_session: AsyncSession):
    store = Store(name="Test Store")
    db_session.add(store)
    await db_session.flush()

    service = MenuService(MenuRepository(db_session))
    category = await service.create_category(
        store.id, CategoryCreate(name="Drinks", display_order=0)
    )
    assert category.name == "Drinks"
    assert category.store_id == store.id


@pytest.mark.asyncio
async def test_create_duplicate_category(db_session: AsyncSession):
    store = Store(name="Test Store")
    db_session.add(store)
    await db_session.flush()

    service = MenuService(MenuRepository(db_session))
    await service.create_category(store.id, CategoryCreate(name="Drinks"))

    with pytest.raises(ConflictError):
        await service.create_category(store.id, CategoryCreate(name="Drinks"))


@pytest.mark.asyncio
async def test_delete_category_with_items_blocked(db_session: AsyncSession):
    store = Store(name="Test Store")
    db_session.add(store)
    await db_session.flush()

    service = MenuService(MenuRepository(db_session))
    category = await service.create_category(store.id, CategoryCreate(name="Drinks"))
    await service.create_item(
        store.id,
        MenuItemCreate(category_id=category.id, name="Coffee", price=3000),
    )

    with pytest.raises(ConflictError, match="active menu items"):
        await service.delete_category(store.id, category.id)


@pytest.mark.asyncio
async def test_soft_delete_menu_item(db_session: AsyncSession):
    store = Store(name="Test Store")
    db_session.add(store)
    await db_session.flush()

    service = MenuService(MenuRepository(db_session))
    category = await service.create_category(store.id, CategoryCreate(name="Drinks"))
    item = await service.create_item(
        store.id,
        MenuItemCreate(category_id=category.id, name="Coffee", price=3000),
    )

    await service.delete_item(store.id, item.id)

    # Item no longer visible
    items = await service.list_items(store.id)
    assert len(items) == 0


@pytest.mark.asyncio
async def test_create_item_invalid_category(db_session: AsyncSession):
    store = Store(name="Test Store")
    db_session.add(store)
    await db_session.flush()

    service = MenuService(MenuRepository(db_session))
    with pytest.raises(NotFoundError, match="Category not found"):
        await service.create_item(
            store.id,
            MenuItemCreate(category_id=9999, name="Coffee", price=3000),
        )
