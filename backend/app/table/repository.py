from datetime import UTC, datetime, date

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Order, OrderHistory, OrderItem, Table, TableSession


class TableRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def list_by_store(self, store_id: int) -> list[Table]:
        result = await self._session.execute(
            select(Table).where(Table.store_id == store_id).order_by(Table.table_number)
        )
        return list(result.scalars().all())

    async def get_by_id(self, store_id: int, table_id: int) -> Table | None:
        result = await self._session.execute(
            select(Table).where(Table.id == table_id, Table.store_id == store_id)
        )
        return result.scalar_one_or_none()

    async def get_by_number(self, store_id: int, table_number: int) -> Table | None:
        result = await self._session.execute(
            select(Table).where(
                Table.store_id == store_id, Table.table_number == table_number
            )
        )
        return result.scalar_one_or_none()

    async def create(self, store_id: int, table_number: int, password_hash: str) -> Table:
        table = Table(
            store_id=store_id, table_number=table_number, password_hash=password_hash
        )
        self._session.add(table)
        await self._session.flush()
        return table

    async def update(self, table: Table, **kwargs) -> Table:
        for key, value in kwargs.items():
            if value is not None:
                setattr(table, key, value)
        await self._session.flush()
        await self._session.refresh(table)
        return table

    async def delete(self, table: Table) -> None:
        await self._session.delete(table)
        await self._session.flush()


class TableSessionRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_active_session(self, store_id: int, table_id: int) -> TableSession | None:
        result = await self._session.execute(
            select(TableSession).where(
                TableSession.store_id == store_id,
                TableSession.table_id == table_id,
                TableSession.completed_at.is_(None),
            )
        )
        return result.scalar_one_or_none()

    async def create_session(self, store_id: int, table_id: int) -> TableSession:
        ts = TableSession(store_id=store_id, table_id=table_id)
        self._session.add(ts)
        await self._session.flush()
        return ts

    async def close_session(self, session: TableSession) -> None:
        session.completed_at = datetime.now(UTC)
        await self._session.flush()


class OrderHistoryRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def create(self, **kwargs) -> OrderHistory:
        history = OrderHistory(**kwargs)
        self._session.add(history)
        await self._session.flush()
        return history

    async def get_history(
        self,
        store_id: int,
        table_id: int,
        date_from: date | None = None,
        date_to: date | None = None,
        cursor: int | None = None,
        limit: int = 20,
    ) -> list[OrderHistory]:
        query = select(OrderHistory).where(
            OrderHistory.store_id == store_id,
            OrderHistory.table_id == table_id,
        )
        if date_from:
            query = query.where(OrderHistory.created_at >= datetime.combine(date_from, datetime.min.time()))
        if date_to:
            query = query.where(OrderHistory.created_at <= datetime.combine(date_to, datetime.max.time()))
        if cursor:
            query = query.where(OrderHistory.id < cursor)
        query = query.order_by(OrderHistory.id.desc()).limit(limit + 1)
        result = await self._session.execute(query)
        return list(result.scalars().all())
