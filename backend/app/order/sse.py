import asyncio
import json
from datetime import UTC, datetime


class SSEEvent:
    def __init__(self, event_type: str, data: dict):
        self.type = event_type
        self.data = data

    def encode(self) -> str:
        return f"event: {self.type}\ndata: {json.dumps(self.data, default=str)}\n\n"


class EventBus:
    def __init__(self) -> None:
        self._channels: dict[int, set[asyncio.Queue]] = {}

    def subscribe(self, store_id: int) -> asyncio.Queue:
        queue: asyncio.Queue = asyncio.Queue()
        if store_id not in self._channels:
            self._channels[store_id] = set()
        self._channels[store_id].add(queue)
        return queue

    def unsubscribe(self, store_id: int, queue: asyncio.Queue) -> None:
        if store_id in self._channels:
            self._channels[store_id].discard(queue)
            if not self._channels[store_id]:
                del self._channels[store_id]

    def publish(self, store_id: int, event: SSEEvent) -> None:
        for queue in self._channels.get(store_id, set()).copy():
            queue.put_nowait(event)

    @property
    def subscriber_count(self) -> dict[int, int]:
        return {sid: len(qs) for sid, qs in self._channels.items()}


event_bus = EventBus()


def publish_order_created(
    store_id: int,
    order_id: int,
    table_id: int,
    table_number: int,
    order_number: str,
    total_amount: int,
    items: list[dict],
) -> None:
    event_bus.publish(
        store_id,
        SSEEvent(
            "order_created",
            {
                "order_id": order_id,
                "table_id": table_id,
                "table_number": table_number,
                "order_number": order_number,
                "total_amount": total_amount,
                "items": items,
                "created_at": datetime.now(UTC).isoformat(),
            },
        ),
    )


def publish_order_updated(
    store_id: int, order_id: int, table_id: int, status: str
) -> None:
    event_bus.publish(
        store_id,
        SSEEvent(
            "order_updated",
            {
                "order_id": order_id,
                "table_id": table_id,
                "status": status,
                "updated_at": datetime.now(UTC).isoformat(),
            },
        ),
    )


def publish_order_deleted(store_id: int, order_id: int, table_id: int) -> None:
    event_bus.publish(
        store_id,
        SSEEvent("order_deleted", {"order_id": order_id, "table_id": table_id}),
    )


def publish_session_completed(
    store_id: int, table_id: int, table_number: int
) -> None:
    event_bus.publish(
        store_id,
        SSEEvent(
            "session_completed",
            {"table_id": table_id, "table_number": table_number},
        ),
    )
