from datetime import UTC, datetime, timedelta

from jose import jwt
from passlib.context import CryptContext

from app.auth.rate_limiter import check_rate_limit
from app.auth.repository import AuthRepository
from app.auth.schemas import (
    AdminLoginRequest,
    TableLoginRequest,
    TokenResponse,
)
from app.common.exceptions import AuthenticationError
from app.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=12)


class AuthService:
    def __init__(self, repo: AuthRepository):
        self._repo = repo

    async def authenticate_admin(self, request: AdminLoginRequest) -> TokenResponse:
        identifier = f"store:{request.store_id}:admin:{request.username}"
        await check_rate_limit(identifier, self._repo)

        admin = await self._repo.get_admin_by_username(
            request.store_id, request.username
        )
        if not admin or not pwd_context.verify(request.password, admin.password_hash):
            await self._repo.record_login_attempt(identifier, success=False)
            raise AuthenticationError("Invalid credentials")

        await self._repo.record_login_attempt(identifier, success=True)

        token = self._create_token(
            sub=str(admin.id),
            store_id=admin.store_id,
            role="admin",
        )
        return TokenResponse(
            access_token=token,
            token_type="bearer",
            expires_in=settings.jwt_expire_seconds,
        )

    async def authenticate_table(self, request: TableLoginRequest) -> TokenResponse:
        identifier = f"store:{request.store_id}:table:{request.table_number}"
        await check_rate_limit(identifier, self._repo)

        table = await self._repo.get_table_by_number(
            request.store_id, request.table_number
        )
        if not table or not pwd_context.verify(request.password, table.password_hash):
            await self._repo.record_login_attempt(identifier, success=False)
            raise AuthenticationError("Invalid credentials")

        await self._repo.record_login_attempt(identifier, success=True)

        token = self._create_token(
            sub=str(table.id),
            store_id=table.store_id,
            role="tablet",
            table_id=table.id,
            table_number=table.table_number,
        )
        return TokenResponse(
            access_token=token,
            token_type="bearer",
            expires_in=settings.jwt_expire_seconds,
        )

    @staticmethod
    def _create_token(*, sub: str, store_id: int, role: str, **extra) -> str:
        now = datetime.now(UTC)
        payload = {
            "sub": sub,
            "store_id": store_id,
            "role": role,
            "iat": now,
            "exp": now + timedelta(seconds=settings.jwt_expire_seconds),
            **extra,
        }
        return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)

    @staticmethod
    def hash_password(password: str) -> str:
        return pwd_context.hash(password)
