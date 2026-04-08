from datetime import UTC, datetime

from app.common.exceptions import NotFoundError, ValidationError
from app.menu.repository import MenuRepository
from app.models import VALID_STATUS_TRANSITIONS, OrderStatus
from app.order.repository import OrderRepository
from app.order.sse import (
    publish_order_created,
    publish_order_deleted,
    publish_order_updated,
)
from app.table.repository import TableRepository, TableSessionRepository


class OrderService:
    def __init__(
        self,
        order_repo: OrderRepository,
        session_repo: TableSessionRepository,
        menu_repo: MenuRepository,
        table_repo: TableRepository,
    ):
        self._order_repo = order_repo
        self._session_repo = session_repo
        self._menu_repo = menu_repo
        self._table_repo = table_repo

    async def create_order(self, store_id: int, table_id: int, items_data: list[dict]):
        # Get or create session
        active_session = await self._session_repo.get_active_session(store_id, table_id)
        if not active_session:
            active_session = await self._session_repo.create_session(store_id, table_id)

        # Validate menu items and build order items
        order_items = []
        total_amount = 0
        for item_req in items_data:
            menu_item = await self._menu_repo.get_item(store_id, item_req["menu_item_id"])
            if not menu_item:
                raise ValidationError(
                    f"Menu item {item_req['menu_item_id']} not available"
                )
            subtotal = menu_item.price * item_req["quantity"]
            total_amount += subtotal
            order_items.append({
                "menu_item_id": menu_item.id,
                "name": menu_item.name,
                "quantity": item_req["quantity"],
                "unit_price": menu_item.price,
            })

        # Generate order number
        count = await self._order_repo.count_today_orders(store_id)
        today = datetime.now(UTC).strftime("%Y%m%d")
        order_number = f"{today}-{count + 1:03d}"

        # Create order
        order = await self._order_repo.create(
            store_id=store_id,
            table_id=table_id,
            session_id=active_session.id,
            order_number=order_number,
            total_amount=total_amount,
            items=order_items,
        )

        # Get table number for SSE
        table = await self._table_repo.get_by_id(store_id, table_id)
        table_number = table.table_number if table else 0

        # Publish SSE event
        publish_order_created(
            store_id=store_id,
            order_id=order.id,
            table_id=table_id,
            table_number=table_number,
            order_number=order_number,
            total_amount=total_amount,
            items=order_items,
        )

        return order

    async def list_orders(
        self,
        store_id: int,
        table_id: int | None = None,
        session_id: int | None = None,
        cursor: int | None = None,
        limit: int = 20,
    ):
        orders = await self._order_repo.list_by_filters(
            store_id, table_id, session_id, cursor, limit
        )
        has_next = len(orders) > limit
        if has_next:
            orders = orders[:limit]
        next_cursor = orders[-1].id if has_next else None
        return {"items": orders, "next_cursor": next_cursor}

    async def get_order(self, store_id: int, order_id: int):
        order = await self._order_repo.get_by_id(store_id, order_id)
        if not order:
            raise NotFoundError("Order not found")
        return order

    async def update_order_status(
        self, store_id: int, order_id: int, new_status: OrderStatus
    ):
        order = await self._order_repo.get_by_id(store_id, order_id)
        if not order:
            raise NotFoundError("Order not found")

        current = OrderStatus(order.status) if isinstance(order.status, str) else order.status
        if new_status not in VALID_STATUS_TRANSITIONS.get(current, set()):
            raise ValidationError(
                f"Invalid status transition: {current.value} → {new_status.value}"
            )

        updated = await self._order_repo.update_status(order, new_status.value)

        publish_order_updated(
            store_id=store_id,
            order_id=order_id,
            table_id=order.table_id,
            status=new_status.value,
        )

        return updated

    async def delete_order(self, store_id: int, order_id: int) -> None:
        order = await self._order_repo.get_by_id(store_id, order_id)
        if not order:
            raise NotFoundError("Order not found")

        await self._order_repo.soft_delete(order)

        publish_order_deleted(
            store_id=store_id,
            order_id=order_id,
            table_id=order.table_id,
        )
