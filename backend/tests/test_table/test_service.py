import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.exceptions import ConflictError, NotFoundError
from app.menu.repository import MenuRepository
from app.models import Category, MenuItem, Order, OrderItem, OrderStatus, Store, Table, TableSession
from app.order.repository import OrderRepository
from app.table.repository import OrderHistoryRepository, TableRepository, TableSessionRepository
from app.table.schemas import TableCreate
from app.table.service import TableService


async def _create_store_table_session(db_session):
    store = Store(name="Test Store")
    db_session.add(store)
    await db_session.flush()
    table = Table(store_id=store.id, table_number=1, password_hash="hashed")
    db_session.add(table)
    await db_session.flush()
    session = TableSession(store_id=store.id, table_id=table.id)
    db_session.add(session)
    await db_session.flush()
    return store, table, session


def _make_service(db_session):
    return TableService(
        table_repo=TableRepository(db_session),
        session_repo=TableSessionRepository(db_session),
        history_repo=OrderHistoryRepository(db_session),
        db_session=db_session,
    )


@pytest.mark.asyncio
async def test_complete_session_archives_orders(db_session: AsyncSession):
    store, table, session = await _create_store_table_session(db_session)

    category = Category(store_id=store.id, name="Drinks", display_order=0)
    db_session.add(category)
    await db_session.flush()
    menu_item = MenuItem(store_id=store.id, category_id=category.id, name="Coffee", price=3000)
    db_session.add(menu_item)
    await db_session.flush()

    order = Order(
        store_id=store.id, table_id=table.id, session_id=session.id,
        order_number="20260408-001", total_amount=6000, status=OrderStatus.COMPLETED,
    )
    db_session.add(order)
    await db_session.flush()
    db_session.add(OrderItem(
        order_id=order.id, menu_item_id=menu_item.id, name="Coffee", quantity=2, unit_price=3000,
    ))
    await db_session.flush()

    service = _make_service(db_session)
    await service.complete_session(store.id, table.id)

    # Session should be closed
    closed = await TableSessionRepository(db_session).get_active_session(store.id, table.id)
    assert closed is None

    # History should exist
    history_repo = OrderHistoryRepository(db_session)
    records = await history_repo.get_history(store.id, table.id)
    assert len(records) == 1
    assert records[0].order_data["order_count"] == 1


@pytest.mark.asyncio
async def test_complete_session_no_active(db_session: AsyncSession):
    store = Store(name="Test Store")
    db_session.add(store)
    await db_session.flush()
    table = Table(store_id=store.id, table_number=1, password_hash="hashed")
    db_session.add(table)
    await db_session.flush()

    service = _make_service(db_session)
    with pytest.raises(NotFoundError, match="No active session"):
        await service.complete_session(store.id, table.id)


@pytest.mark.asyncio
async def test_delete_table_with_active_session_blocked(db_session: AsyncSession):
    store, table, session = await _create_store_table_session(db_session)

    service = _make_service(db_session)
    with pytest.raises(ConflictError, match="Complete active session"):
        await service.delete_table(store.id, table.id)
