import asyncio
import json
from datetime import UTC, datetime, timedelta

import aioboto3

from app.common.logging import get_logger
from app.config import settings

logger = get_logger(__name__)

_session = aioboto3.Session()


class _CachedSecret:
    def __init__(self, value: dict, fetched_at: datetime):
        self.value = value
        self.fetched_at = fetched_at

    def is_expired(self, ttl: timedelta) -> bool:
        return datetime.now(UTC) - self.fetched_at > ttl


class SecretsCache:
    TTL = timedelta(hours=1)

    def __init__(self) -> None:
        self._cache: dict[str, _CachedSecret] = {}
        self._lock = asyncio.Lock()

    async def get(self, secret_name: str) -> dict:
        cached = self._cache.get(secret_name)
        if cached and not cached.is_expired(self.TTL):
            return cached.value

        async with self._lock:
            cached = self._cache.get(secret_name)
            if cached and not cached.is_expired(self.TTL):
                return cached.value

            logger.info("Fetching secret from Secrets Manager", secret=secret_name)
            async with _session.client(
                "secretsmanager", region_name=settings.s3_region
            ) as client:
                response = await client.get_secret_value(SecretId=secret_name)
                value = json.loads(response["SecretString"])

            self._cache[secret_name] = _CachedSecret(
                value=value, fetched_at=datetime.now(UTC)
            )
            return value

    async def preload(self, secret_names: list[str]) -> None:
        for name in secret_names:
            await self.get(name)


secrets_cache = SecretsCache()


async def load_production_secrets() -> None:
    db_creds = await secrets_cache.get(settings.secrets_db_credentials)
    settings.db_username = db_creds["username"]
    settings.db_password = db_creds["password"]

    jwt_secret = await secrets_cache.get(settings.secrets_jwt_secret)
    settings.jwt_secret_key = jwt_secret["secret_key"]

    logger.info("Production secrets loaded successfully")
