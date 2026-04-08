import asyncio
import json

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.dependencies import TokenPayload, require_role, verify_store_access
from app.database import get_db_session
from app.menu.repository import MenuRepository
from app.order.repository import OrderRepository
from app.order.schemas import (
    CreateOrderRequest,
    OrderResponse,
    UpdateStatusRequest,
)
from app.order.service import OrderService
from app.order.sse import event_bus
from app.table.repository import TableRepository, TableSessionRepository

router = APIRouter(prefix="/api/stores/{store_id}/orders", tags=["Order"])


async def _get_order_service(
    session: AsyncSession = Depends(get_db_session),
) -> OrderService:
    return OrderService(
        order_repo=OrderRepository(session),
        session_repo=TableSessionRepository(session),
        menu_repo=MenuRepository(session),
        table_repo=TableRepository(session),
    )


@router.post(
    "",
    response_model=OrderResponse,
    status_code=201,
    summary="Create new order",
    description="Create an order from the table tablet. Auto-creates session if none active.",
)
async def create_order(
    store_id: int,
    body: CreateOrderRequest,
    user: TokenPayload = Depends(require_role(["tablet"])),
    _access: TokenPayload = Depends(verify_store_access),
    service: OrderService = Depends(_get_order_service),
):
    items_data = [item.model_dump() for item in body.items]
    order = await service.create_order(store_id, user.table_id, items_data)
    return OrderResponse.model_validate(order)


@router.get(
    "",
    summary="List orders",
    description="List orders for a store. Tablet sees current session only.",
)
async def list_orders(
    store_id: int,
    table_id: int | None = Query(None, gt=0),
    session_id: int | None = Query(None, gt=0),
    cursor: int | None = Query(None, ge=1),
    limit: int = Query(20, ge=1, le=100),
    user: TokenPayload = Depends(require_role(["admin", "tablet"])),
    _access: TokenPayload = Depends(verify_store_access),
    service: OrderService = Depends(_get_order_service),
):
    # Tablet can only see their own session
    if user.role == "tablet":
        table_id = user.table_id

    result = await service.list_orders(store_id, table_id, session_id, cursor, limit)
    return {
        "items": [OrderResponse.model_validate(o) for o in result["items"]],
        "next_cursor": result["next_cursor"],
    }


@router.get(
    "/{order_id}",
    response_model=OrderResponse,
    summary="Get order details",
)
async def get_order(
    store_id: int,
    order_id: int,
    _user: TokenPayload = Depends(require_role(["admin", "tablet"])),
    _access: TokenPayload = Depends(verify_store_access),
    service: OrderService = Depends(_get_order_service),
):
    order = await service.get_order(store_id, order_id)
    return OrderResponse.model_validate(order)


@router.put(
    "/{order_id}/status",
    response_model=OrderResponse,
    summary="Update order status",
    description="Transition order status. Valid: pending→preparing→completed.",
)
async def update_order_status(
    store_id: int,
    order_id: int,
    body: UpdateStatusRequest,
    _user: TokenPayload = Depends(require_role(["admin"])),
    _access: TokenPayload = Depends(verify_store_access),
    service: OrderService = Depends(_get_order_service),
):
    order = await service.update_order_status(store_id, order_id, body.status)
    return OrderResponse.model_validate(order)


@router.delete(
    "/{order_id}",
    status_code=204,
    summary="Delete order (soft-delete)",
    description="Admin override: soft-delete an order.",
)
async def delete_order(
    store_id: int,
    order_id: int,
    _user: TokenPayload = Depends(require_role(["admin"])),
    _access: TokenPayload = Depends(verify_store_access),
    service: OrderService = Depends(_get_order_service),
):
    await service.delete_order(store_id, order_id)


@router.get(
    "/stream",
    summary="SSE order stream",
    description="Real-time order event stream. Server-Sent Events.",
)
async def order_stream(
    store_id: int,
    _user: TokenPayload = Depends(require_role(["admin", "tablet"])),
    _access: TokenPayload = Depends(verify_store_access),
):
    queue = event_bus.subscribe(store_id)

    async def _generate():
        try:
            while True:
                event = await queue.get()
                yield event.encode()
        except asyncio.CancelledError:
            pass
        finally:
            event_bus.unsubscribe(store_id, queue)

    return StreamingResponse(
        _generate(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive"},
    )
