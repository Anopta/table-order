import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Category, Store


@pytest.mark.asyncio
async def test_list_categories(client: AsyncClient, db_session: AsyncSession, admin_token: str):
    store = Store(name="Test Store")
    db_session.add(store)
    await db_session.flush()
    db_session.add(Category(store_id=store.id, name="Drinks", display_order=0))
    db_session.add(Category(store_id=store.id, name="Food", display_order=1))
    await db_session.commit()

    response = await client.get(
        f"/api/stores/{store.id}/menu/categories",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["name"] == "Drinks"


@pytest.mark.asyncio
async def test_create_category_endpoint(client: AsyncClient, db_session: AsyncSession, admin_token: str):
    store = Store(name="Test Store")
    db_session.add(store)
    await db_session.commit()

    response = await client.post(
        f"/api/stores/{store.id}/menu/categories",
        json={"name": "Desserts", "display_order": 2},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert response.status_code == 201
    assert response.json()["name"] == "Desserts"


@pytest.mark.asyncio
async def test_create_menu_item_endpoint(client: AsyncClient, db_session: AsyncSession, admin_token: str):
    store = Store(name="Test Store")
    db_session.add(store)
    await db_session.flush()
    category = Category(store_id=store.id, name="Drinks", display_order=0)
    db_session.add(category)
    await db_session.commit()

    response = await client.post(
        f"/api/stores/{store.id}/menu/items",
        json={
            "category_id": category.id,
            "name": "Americano",
            "price": 4500,
            "description": "Hot coffee",
        },
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Americano"
    assert data["price"] == 4500
