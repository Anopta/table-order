import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.repository import AuthRepository
from app.auth.schemas import AdminLoginRequest, TableLoginRequest
from app.auth.service import AuthService
from app.common.exceptions import AuthenticationError
from app.models import Admin, Store, Table


@pytest.mark.asyncio
async def test_authenticate_admin_success(db_session: AsyncSession):
    store = Store(name="Test Store")
    db_session.add(store)
    await db_session.flush()

    password_hash = AuthService.hash_password("securepass123")
    admin = Admin(store_id=store.id, username="admin1", password_hash=password_hash)
    db_session.add(admin)
    await db_session.flush()

    repo = AuthRepository(db_session)
    service = AuthService(repo)

    result = await service.authenticate_admin(
        AdminLoginRequest(store_id=store.id, username="admin1", password="securepass123")
    )
    assert result.access_token
    assert result.token_type == "bearer"
    assert result.expires_in == 57600


@pytest.mark.asyncio
async def test_authenticate_admin_wrong_password(db_session: AsyncSession):
    store = Store(name="Test Store")
    db_session.add(store)
    await db_session.flush()

    password_hash = AuthService.hash_password("correctpassword")
    admin = Admin(store_id=store.id, username="admin1", password_hash=password_hash)
    db_session.add(admin)
    await db_session.flush()

    repo = AuthRepository(db_session)
    service = AuthService(repo)

    with pytest.raises(AuthenticationError):
        await service.authenticate_admin(
            AdminLoginRequest(store_id=store.id, username="admin1", password="wrongpassword")
        )


@pytest.mark.asyncio
async def test_authenticate_admin_user_not_found(db_session: AsyncSession):
    store = Store(name="Test Store")
    db_session.add(store)
    await db_session.flush()

    repo = AuthRepository(db_session)
    service = AuthService(repo)

    with pytest.raises(AuthenticationError):
        await service.authenticate_admin(
            AdminLoginRequest(store_id=store.id, username="nonexistent", password="somepassword")
        )


@pytest.mark.asyncio
async def test_authenticate_table_success(db_session: AsyncSession):
    store = Store(name="Test Store")
    db_session.add(store)
    await db_session.flush()

    password_hash = AuthService.hash_password("tablepass1")
    table = Table(store_id=store.id, table_number=5, password_hash=password_hash)
    db_session.add(table)
    await db_session.flush()

    repo = AuthRepository(db_session)
    service = AuthService(repo)

    result = await service.authenticate_table(
        TableLoginRequest(store_id=store.id, table_number=5, password="tablepass1")
    )
    assert result.access_token
    assert result.token_type == "bearer"


@pytest.mark.asyncio
async def test_hash_password():
    hashed = AuthService.hash_password("mypassword")
    assert hashed != "mypassword"
    assert hashed.startswith("$2b$")
