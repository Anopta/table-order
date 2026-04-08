import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import (
    Admin,
    Category,
    LoginAttempt,
    MenuItem,
    Order,
    OrderItem,
    OrderStatus,
    Store,
    Table,
    TableSession,
)


@pytest.mark.asyncio
async def test_create_store(db_session: AsyncSession):
    store = Store(name="Test Store", address="123 Main St", phone="010-1234-5678")
    db_session.add(store)
    await db_session.flush()

    assert store.id is not None
    assert store.name == "Test Store"


@pytest.mark.asyncio
async def test_create_admin(db_session: AsyncSession):
    store = Store(name="Test Store")
    db_session.add(store)
    await db_session.flush()

    admin = Admin(store_id=store.id, username="admin1", password_hash="hashed")
    db_session.add(admin)
    await db_session.flush()

    assert admin.id is not None
    assert admin.store_id == store.id


@pytest.mark.asyncio
async def test_create_table_and_session(db_session: AsyncSession):
    store = Store(name="Test Store")
    db_session.add(store)
    await db_session.flush()

    table = Table(store_id=store.id, table_number=1, password_hash="hashed")
    db_session.add(table)
    await db_session.flush()

    session = TableSession(table_id=table.id, store_id=store.id)
    db_session.add(session)
    await db_session.flush()

    assert session.id is not None
    assert session.completed_at is None


@pytest.mark.asyncio
async def test_create_menu_item_with_category(db_session: AsyncSession):
    store = Store(name="Test Store")
    db_session.add(store)
    await db_session.flush()

    category = Category(store_id=store.id, name="Drinks", display_order=0)
    db_session.add(category)
    await db_session.flush()

    item = MenuItem(
        store_id=store.id,
        category_id=category.id,
        name="Americano",
        price=4500,
        description="Hot coffee",
    )
    db_session.add(item)
    await db_session.flush()

    assert item.id is not None
    assert item.is_deleted is False


@pytest.mark.asyncio
async def test_create_order_with_items(db_session: AsyncSession):
    store = Store(name="Test Store")
    db_session.add(store)
    await db_session.flush()

    table = Table(store_id=store.id, table_number=1, password_hash="hashed")
    db_session.add(table)
    await db_session.flush()

    session = TableSession(table_id=table.id, store_id=store.id)
    db_session.add(session)
    await db_session.flush()

    category = Category(store_id=store.id, name="Drinks", display_order=0)
    db_session.add(category)
    await db_session.flush()

    menu_item = MenuItem(
        store_id=store.id, category_id=category.id, name="Latte", price=5000
    )
    db_session.add(menu_item)
    await db_session.flush()

    order = Order(
        store_id=store.id,
        table_id=table.id,
        session_id=session.id,
        order_number="20260408-001",
        total_amount=10000,
        status=OrderStatus.PENDING,
    )
    db_session.add(order)
    await db_session.flush()

    order_item = OrderItem(
        order_id=order.id,
        menu_item_id=menu_item.id,
        name="Latte",
        quantity=2,
        unit_price=5000,
    )
    db_session.add(order_item)
    await db_session.flush()

    assert order.id is not None
    assert order_item.order_id == order.id
    assert order.is_deleted is False


@pytest.mark.asyncio
async def test_login_attempt(db_session: AsyncSession):
    attempt = LoginAttempt(identifier="store:1:admin:test", success=False)
    db_session.add(attempt)
    await db_session.flush()

    assert attempt.id is not None
    assert attempt.success is False
