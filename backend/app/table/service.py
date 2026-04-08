from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy import select, func

from app.auth.service import AuthService
from app.common.exceptions import ConflictError, NotFoundError
from app.models import Order, OrderItem, TableSession
from app.order.sse import publish_session_completed
from app.table.repository import (
    OrderHistoryRepository,
    TableRepository,
    TableSessionRepository,
)
from app.table.schemas import TableCreate, TableUpdate


class TableService:
    def __init__(
        self,
        table_repo: TableRepository,
        session_repo: TableSessionRepository,
        history_repo: OrderHistoryRepository,
        db_session: AsyncSession,
    ):
        self._table_repo = table_repo
        self._session_repo = session_repo
        self._history_repo = history_repo
        self._db = db_session

    async def list_tables(self, store_id: int):
        tables = await self._table_repo.list_by_store(store_id)
        result = []
        for table in tables:
            active_session = await self._session_repo.get_active_session(
                store_id, table.id
            )
            total = 0
            if active_session:
                total_result = await self._db.execute(
                    select(func.coalesce(func.sum(Order.total_amount), 0)).where(
                        Order.session_id == active_session.id,
                        Order.is_deleted == False,  # noqa: E712
                    )
                )
                total = total_result.scalar_one()
            result.append({
                "table": table,
                "active_session_id": active_session.id if active_session else None,
                "session_started_at": active_session.started_at if active_session else None,
                "session_total_amount": total,
            })
        return result

    async def create_table(self, store_id: int, data: TableCreate):
        existing = await self._table_repo.get_by_number(store_id, data.table_number)
        if existing:
            raise ConflictError("Table number already exists")
        password_hash = AuthService.hash_password(data.password)
        return await self._table_repo.create(store_id, data.table_number, password_hash)

    async def get_table(self, store_id: int, table_id: int):
        table = await self._table_repo.get_by_id(store_id, table_id)
        if not table:
            raise NotFoundError("Table not found")
        return table

    async def update_table(self, store_id: int, table_id: int, data: TableUpdate):
        table = await self._table_repo.get_by_id(store_id, table_id)
        if not table:
            raise NotFoundError("Table not found")
        if data.table_number and data.table_number != table.table_number:
            dup = await self._table_repo.get_by_number(store_id, data.table_number)
            if dup:
                raise ConflictError("Table number already exists")
        update_data = data.model_dump(exclude_unset=True)
        if "password" in update_data:
            update_data["password_hash"] = AuthService.hash_password(update_data.pop("password"))
        return await self._table_repo.update(table, **update_data)

    async def delete_table(self, store_id: int, table_id: int) -> None:
        table = await self._table_repo.get_by_id(store_id, table_id)
        if not table:
            raise NotFoundError("Table not found")
        active = await self._session_repo.get_active_session(store_id, table_id)
        if active:
            raise ConflictError("Complete active session before deleting table")
        await self._table_repo.delete(table)

    async def complete_session(self, store_id: int, table_id: int) -> None:
        table = await self._table_repo.get_by_id(store_id, table_id)
        if not table:
            raise NotFoundError("Table not found")

        active = await self._session_repo.get_active_session(store_id, table_id)
        if not active:
            raise NotFoundError("No active session")

        # Collect orders with items
        orders_result = await self._db.execute(
            select(Order)
            .options(selectinload(Order.items))
            .where(
                Order.session_id == active.id,
                Order.is_deleted == False,  # noqa: E712
            )
            .order_by(Order.created_at.asc())
        )
        orders = list(orders_result.scalars().all())

        # Serialize to JSON
        total_session_amount = sum(o.total_amount for o in orders)
        order_data = {
            "orders": [
                {
                    "order_number": o.order_number,
                    "total_amount": o.total_amount,
                    "status": o.status.value if hasattr(o.status, "value") else o.status,
                    "items": [
                        {
                            "name": item.name,
                            "quantity": item.quantity,
                            "unit_price": item.unit_price,
                        }
                        for item in o.items
                    ],
                    "created_at": o.created_at.isoformat(),
                }
                for o in orders
            ],
            "table_number": table.table_number,
            "total_session_amount": total_session_amount,
            "order_count": len(orders),
        }

        # Archive
        now = datetime.now(UTC)
        await self._history_repo.create(
            store_id=store_id,
            table_id=table_id,
            session_id=active.id,
            order_data=order_data,
            session_started_at=active.started_at,
            session_completed_at=now,
        )

        # Delete orders (CASCADE deletes items)
        for order in orders:
            await self._db.delete(order)

        # Also delete soft-deleted orders for this session
        deleted_orders_result = await self._db.execute(
            select(Order).where(
                Order.session_id == active.id,
                Order.is_deleted == True,  # noqa: E712
            )
        )
        for order in deleted_orders_result.scalars().all():
            await self._db.delete(order)

        # Close session
        await self._session_repo.close_session(active)

        # SSE event (after commit via dependency)
        publish_session_completed(store_id, table_id, table.table_number)

    async def get_table_history(
        self,
        store_id: int,
        table_id: int,
        date_from=None,
        date_to=None,
        cursor=None,
        limit=20,
    ):
        table = await self._table_repo.get_by_id(store_id, table_id)
        if not table:
            raise NotFoundError("Table not found")
        records = await self._history_repo.get_history(
            store_id, table_id, date_from, date_to, cursor, limit
        )
        has_next = len(records) > limit
        if has_next:
            records = records[:limit]
        next_cursor = records[-1].id if has_next else None
        return {"items": records, "next_cursor": next_cursor}
