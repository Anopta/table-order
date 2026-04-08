import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Store


@pytest.mark.asyncio
async def test_get_store(client: AsyncClient, db_session: AsyncSession, admin_token: str):
    store = Store(name="Test Store", address="123 Main St", phone="010-1234")
    db_session.add(store)
    await db_session.commit()

    response = await client.get(
        f"/api/stores/{store.id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Test Store"
    assert data["address"] == "123 Main St"


@pytest.mark.asyncio
async def test_get_store_not_found(client: AsyncClient, admin_token: str):
    response = await client.get(
        "/api/stores/9999",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_store_unauthorized(client: AsyncClient, db_session: AsyncSession):
    response = await client.get("/api/stores/1")
    assert response.status_code == 401
