from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Admin, LoginAttempt, Table


class AuthRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_admin_by_username(
        self, store_id: int, username: str
    ) -> Admin | None:
        result = await self._session.execute(
            select(Admin).where(
                Admin.store_id == store_id,
                Admin.username == username,
            )
        )
        return result.scalar_one_or_none()

    async def get_table_by_number(
        self, store_id: int, table_number: int
    ) -> Table | None:
        result = await self._session.execute(
            select(Table).where(
                Table.store_id == store_id,
                Table.table_number == table_number,
            )
        )
        return result.scalar_one_or_none()

    async def get_recent_failed_attempts(
        self, identifier: str, since: datetime
    ) -> list[LoginAttempt]:
        result = await self._session.execute(
            select(LoginAttempt)
            .where(
                LoginAttempt.identifier == identifier,
                LoginAttempt.attempted_at >= since,
            )
            .order_by(LoginAttempt.attempted_at.desc())
        )
        return list(result.scalars().all())

    async def record_login_attempt(
        self, identifier: str, success: bool
    ) -> None:
        attempt = LoginAttempt(
            identifier=identifier,
            success=success,
            attempted_at=datetime.now(UTC),
        )
        self._session.add(attempt)
        await self._session.flush()

    async def cleanup_old_attempts(self, hours: int = 24) -> int:
        cutoff = datetime.now(UTC) - timedelta(hours=hours)
        result = await self._session.execute(
            LoginAttempt.__table__.delete().where(
                LoginAttempt.attempted_at < cutoff
            )
        )
        return result.rowcount
