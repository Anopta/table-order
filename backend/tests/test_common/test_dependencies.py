from datetime import UTC, datetime, timedelta

import pytest
from jose import jwt

from app.common.dependencies import TokenPayload, get_current_user
from app.common.exceptions import AuthenticationError
from app.config import settings


@pytest.mark.asyncio
async def test_get_current_user_valid_token():
    payload = {
        "sub": "1",
        "store_id": 1,
        "role": "admin",
        "iat": datetime.now(UTC),
        "exp": datetime.now(UTC) + timedelta(hours=16),
    }
    token = jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
    user = await get_current_user(token)

    assert user.sub == "1"
    assert user.store_id == 1
    assert user.role == "admin"


@pytest.mark.asyncio
async def test_get_current_user_expired_token():
    payload = {
        "sub": "1",
        "store_id": 1,
        "role": "admin",
        "iat": datetime.now(UTC) - timedelta(hours=17),
        "exp": datetime.now(UTC) - timedelta(hours=1),
    }
    token = jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)

    with pytest.raises(AuthenticationError):
        await get_current_user(token)


@pytest.mark.asyncio
async def test_get_current_user_invalid_token():
    with pytest.raises(AuthenticationError):
        await get_current_user("invalid.token.here")


def test_token_payload_admin():
    payload = TokenPayload(sub="1", store_id=1, role="admin")
    assert payload.table_id is None
    assert payload.role == "admin"


def test_token_payload_tablet():
    payload = TokenPayload(sub="1", store_id=1, role="tablet", table_id=5, table_number=3)
    assert payload.table_id == 5
    assert payload.table_number == 3
