from datetime import UTC, datetime

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt

from app.common.exceptions import AuthenticationError, AuthorizationError
from app.config import settings

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/admin/login")


class TokenPayload:
    def __init__(self, sub: str, store_id: int, role: str, **kwargs: object):
        self.sub = sub
        self.store_id = store_id
        self.role = role
        self.table_id: int | None = kwargs.get("table_id")  # type: ignore[assignment]
        self.table_number: int | None = kwargs.get("table_number")  # type: ignore[assignment]


async def get_current_user(
    token: str = Depends(oauth2_scheme),
) -> TokenPayload:
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
            options={"leeway": 30},
        )
    except JWTError as e:
        raise AuthenticationError("Invalid or expired token") from e

    exp = payload.get("exp")
    if exp and datetime.fromtimestamp(exp, tz=UTC) < datetime.now(UTC):
        raise AuthenticationError("Token has expired")

    return TokenPayload(
        sub=payload.get("sub", ""),
        store_id=payload.get("store_id", 0),
        role=payload.get("role", ""),
        table_id=payload.get("table_id"),
        table_number=payload.get("table_number"),
    )


def require_role(allowed_roles: list[str]):
    async def _check_role(
        user: TokenPayload = Depends(get_current_user),
    ) -> TokenPayload:
        if user.role not in allowed_roles:
            raise AuthorizationError("Insufficient permissions")
        return user

    return _check_role


async def verify_store_access(
    store_id: int,
    user: TokenPayload = Depends(get_current_user),
) -> TokenPayload:
    if user.store_id != store_id:
        raise AuthorizationError("Store access denied")
    return user
