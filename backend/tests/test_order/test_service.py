import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.exceptions import NotFoundError, ValidationError
from app.menu.repository import MenuRepository
from app.models import (
    Category, MenuItem, Order, OrderStatus, Store, Table, TableSession,
    VALID_STATUS_TRANSITIONS,
)
from app.order.repository import OrderRepository
from app.order.service import OrderService
from app.table.repository import TableRepository, TableSessionRepository


async def _setup(db_session):
    store = Store(name="Test Store")
    db_session.add(store)
    await db_session.flush()
    table = Table(store_id=store.id, table_number=1, password_hash="h")
    db_session.add(table)
    await db_session.flush()
    category = Category(store_id=store.id, name="Drinks", display_order=0)
    db_session.add(category)
    await db_session.flush()
    item = MenuItem(store_id=store.id, category_id=category.id, name="Coffee", price=3000)
    db_session.add(item)
    await db_session.flush()
    return store, table, item


def _make_service(db_session):
    return OrderService(
        order_repo=OrderRepository(db_session),
        session_repo=TableSessionRepository(db_session),
        menu_repo=MenuRepository(db_session),
        table_repo=TableRepository(db_session),
    )


@pytest.mark.asyncio
async def test_create_order_auto_session(db_session: AsyncSession):
    store, table, item = await _setup(db_session)
    service = _make_service(db_session)

    order = await service.create_order(
        store.id, table.id, [{"menu_item_id": item.id, "quantity": 2}]
    )
    assert order.order_number.endswith("-001")
    assert order.total_amount == 6000
    assert order.status == OrderStatus.PENDING
    assert len(order.items) == 1


@pytest.mark.asyncio
async def test_create_order_invalid_item(db_session: AsyncSession):
    store, table, _ = await _setup(db_session)
    service = _make_service(db_session)

    with pytest.raises(ValidationError, match="not available"):
        await service.create_order(
            store.id, table.id, [{"menu_item_id": 9999, "quantity": 1}]
        )


@pytest.mark.asyncio
async def test_status_transition_valid(db_session: AsyncSession):
    store, table, item = await _setup(db_session)
    service = _make_service(db_session)

    order = await service.create_order(
        store.id, table.id, [{"menu_item_id": item.id, "quantity": 1}]
    )
    updated = await service.update_order_status(store.id, order.id, OrderStatus.PREPARING)
    assert updated.status == OrderStatus.PREPARING


@pytest.mark.asyncio
async def test_status_transition_invalid(db_session: AsyncSession):
    store, table, item = await _setup(db_session)
    service = _make_service(db_session)

    order = await service.create_order(
        store.id, table.id, [{"menu_item_id": item.id, "quantity": 1}]
    )
    with pytest.raises(ValidationError, match="Invalid status transition"):
        await service.update_order_status(store.id, order.id, OrderStatus.COMPLETED)


@pytest.mark.asyncio
async def test_soft_delete_order(db_session: AsyncSession):
    store, table, item = await _setup(db_session)
    service = _make_service(db_session)

    order = await service.create_order(
        store.id, table.id, [{"menu_item_id": item.id, "quantity": 1}]
    )
    await service.delete_order(store.id, order.id)

    with pytest.raises(NotFoundError):
        await service.get_order(store.id, order.id)


def test_valid_status_transitions():
    assert OrderStatus.PREPARING in VALID_STATUS_TRANSITIONS[OrderStatus.PENDING]
    assert OrderStatus.COMPLETED in VALID_STATUS_TRANSITIONS[OrderStatus.PREPARING]
    assert len(VALID_STATUS_TRANSITIONS[OrderStatus.COMPLETED]) == 0
