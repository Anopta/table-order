import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Store, Table


@pytest.mark.asyncio
async def test_create_table_endpoint(client: AsyncClient, db_session: AsyncSession, admin_token: str):
    store = Store(name="Test Store")
    db_session.add(store)
    await db_session.commit()

    response = await client.post(
        f"/api/stores/{store.id}/tables",
        json={"table_number": 1, "password": "tablepass1"},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert response.status_code == 201
    assert response.json()["table_number"] == 1


@pytest.mark.asyncio
async def test_list_tables(client: AsyncClient, db_session: AsyncSession, admin_token: str):
    store = Store(name="Test Store")
    db_session.add(store)
    await db_session.flush()
    db_session.add(Table(store_id=store.id, table_number=1, password_hash="h"))
    db_session.add(Table(store_id=store.id, table_number=2, password_hash="h"))
    await db_session.commit()

    response = await client.get(
        f"/api/stores/{store.id}/tables",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert response.status_code == 200
    assert len(response.json()) == 2
