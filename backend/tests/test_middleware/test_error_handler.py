import pytest
from httpx import AsyncClient

from app.common.exceptions import (
    AuthenticationError,
    AuthorizationError,
    NotFoundError,
    RateLimitError,
    ValidationError,
)


@pytest.mark.asyncio
async def test_security_headers_present(client: AsyncClient):
    response = await client.get("/health")
    assert response.headers.get("X-Content-Type-Options") == "nosniff"
    assert response.headers.get("X-Frame-Options") == "DENY"
    assert response.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"
    assert "max-age=31536000" in response.headers.get("Strict-Transport-Security", "")


@pytest.mark.asyncio
async def test_request_id_present(client: AsyncClient):
    response = await client.get("/health")
    assert response.headers.get("X-Request-ID") is not None
    assert len(response.headers["X-Request-ID"]) == 36  # UUID length


def test_exception_status_codes():
    assert ValidationError().status_code == 400
    assert AuthenticationError().status_code == 401
    assert AuthorizationError().status_code == 403
    assert NotFoundError().status_code == 404
    assert RateLimitError().status_code == 429


def test_rate_limit_error_retry_after():
    error = RateLimitError(retry_after=30)
    assert error.retry_after == 30
