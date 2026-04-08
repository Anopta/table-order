import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Category, MenuItem, Store, Table


@pytest.mark.asyncio
async def test_create_order_endpoint(client: AsyncClient, db_session: AsyncSession, tablet_token: str):
    store = Store(name="Test Store")
    db_session.add(store)
    await db_session.flush()
    table = Table(store_id=store.id, table_number=5, password_hash="h")
    db_session.add(table)
    await db_session.flush()
    category = Category(store_id=store.id, name="Drinks", display_order=0)
    db_session.add(category)
    await db_session.flush()
    item = MenuItem(store_id=store.id, category_id=category.id, name="Coffee", price=3000)
    db_session.add(item)
    await db_session.commit()

    response = await client.post(
        f"/api/stores/{store.id}/orders",
        json={"items": [{"menu_item_id": item.id, "quantity": 2}]},
        headers={"Authorization": f"Bearer {tablet_token}"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["total_amount"] == 6000
    assert len(data["items"]) == 1


@pytest.mark.asyncio
async def test_create_order_empty_items(client: AsyncClient, tablet_token: str):
    response = await client.post(
        "/api/stores/1/orders",
        json={"items": []},
        headers={"Authorization": f"Bearer {tablet_token}"},
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_list_orders_unauthorized(client: AsyncClient):
    response = await client.get("/api/stores/1/orders")
    assert response.status_code == 401
