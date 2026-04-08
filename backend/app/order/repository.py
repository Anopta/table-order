from datetime import UTC, datetime, date

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Order, OrderItem, OrderStatus


class OrderRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def create(
        self,
        store_id: int,
        table_id: int,
        session_id: int,
        order_number: str,
        total_amount: int,
        items: list[dict],
    ) -> Order:
        order = Order(
            store_id=store_id,
            table_id=table_id,
            session_id=session_id,
            order_number=order_number,
            total_amount=total_amount,
            status=OrderStatus.PENDING,
        )
        self._session.add(order)
        await self._session.flush()

        for item_data in items:
            order_item = OrderItem(
                order_id=order.id,
                menu_item_id=item_data["menu_item_id"],
                name=item_data["name"],
                quantity=item_data["quantity"],
                unit_price=item_data["unit_price"],
            )
            self._session.add(order_item)
        await self._session.flush()

        # Reload with items
        result = await self._session.execute(
            select(Order).options(selectinload(Order.items)).where(Order.id == order.id)
        )
        return result.scalar_one()

    async def list_by_filters(
        self,
        store_id: int,
        table_id: int | None = None,
        session_id: int | None = None,
        cursor: int | None = None,
        limit: int = 20,
    ) -> list[Order]:
        query = (
            select(Order)
            .options(selectinload(Order.items))
            .where(Order.store_id == store_id, Order.is_deleted == False)  # noqa: E712
        )
        if table_id:
            query = query.where(Order.table_id == table_id)
        if session_id:
            query = query.where(Order.session_id == session_id)
        if cursor:
            query = query.where(Order.id < cursor)
        query = query.order_by(Order.id.desc()).limit(limit + 1)
        result = await self._session.execute(query)
        return list(result.scalars().unique().all())

    async def get_by_id(self, store_id: int, order_id: int) -> Order | None:
        result = await self._session.execute(
            select(Order)
            .options(selectinload(Order.items))
            .where(
                Order.id == order_id,
                Order.store_id == store_id,
                Order.is_deleted == False,  # noqa: E712
            )
        )
        return result.scalar_one_or_none()

    async def update_status(self, order: Order, status: str) -> Order:
        order.status = status
        await self._session.flush()
        await self._session.refresh(order)
        return order

    async def soft_delete(self, order: Order) -> None:
        order.is_deleted = True
        await self._session.flush()

    async def count_today_orders(self, store_id: int) -> int:
        today = datetime.now(UTC).date()
        today_start = datetime.combine(today, datetime.min.time())
        result = await self._session.execute(
            select(func.count(Order.id)).where(
                Order.store_id == store_id,
                Order.created_at >= today_start,
            )
        )
        return result.scalar_one()
