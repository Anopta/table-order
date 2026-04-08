import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.service import AuthService
from app.models import Admin, Store, Table


@pytest.mark.asyncio
async def test_admin_login_endpoint(client: AsyncClient, db_session: AsyncSession):
    store = Store(name="Test Store")
    db_session.add(store)
    await db_session.flush()

    password_hash = AuthService.hash_password("securepass123")
    admin = Admin(store_id=store.id, username="admin1", password_hash=password_hash)
    db_session.add(admin)
    await db_session.commit()

    response = await client.post(
        "/api/auth/admin/login",
        json={"store_id": store.id, "username": "admin1", "password": "securepass123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_admin_login_invalid_credentials(client: AsyncClient, db_session: AsyncSession):
    store = Store(name="Test Store")
    db_session.add(store)
    await db_session.commit()

    response = await client.post(
        "/api/auth/admin/login",
        json={"store_id": store.id, "username": "nobody", "password": "wrongpassword"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_table_login_endpoint(client: AsyncClient, db_session: AsyncSession):
    store = Store(name="Test Store")
    db_session.add(store)
    await db_session.flush()

    password_hash = AuthService.hash_password("tablepass1")
    table = Table(store_id=store.id, table_number=5, password_hash=password_hash)
    db_session.add(table)
    await db_session.commit()

    response = await client.post(
        "/api/auth/table/login",
        json={"store_id": store.id, "table_number": 5, "password": "tablepass1"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data


@pytest.mark.asyncio
async def test_verify_token_valid(client: AsyncClient, admin_token: str):
    response = await client.post(
        "/api/auth/token/verify",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["valid"] is True
    assert data["role"] == "admin"


@pytest.mark.asyncio
async def test_verify_token_invalid(client: AsyncClient):
    response = await client.post(
        "/api/auth/token/verify",
        headers={"Authorization": "Bearer invalidtoken"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_logout(client: AsyncClient, admin_token: str):
    response = await client.post(
        "/api/auth/logout",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_admin_login_validation_error(client: AsyncClient):
    response = await client.post(
        "/api/auth/admin/login",
        json={"store_id": 0, "username": "ab", "password": "short"},
    )
    assert response.status_code == 422
