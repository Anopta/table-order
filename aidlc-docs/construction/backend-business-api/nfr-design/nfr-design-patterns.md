# NFR Design Patterns - Unit 2: Backend Business API

## Inherited Patterns
All Unit 1 patterns apply: DI via Depends(), middleware chain, global error handler, async DB sessions, structured logging. See `aidlc-docs/construction/backend-foundation/nfr-design/`.

---

## 1. SSE EventBus Pattern

### In-Memory Pub/Sub with Async Queues

```python
class SSEEvent:
    def __init__(self, event_type: str, data: dict):
        self.type = event_type
        self.data = data

class EventBus:
    def __init__(self):
        self._channels: dict[int, set[asyncio.Queue]] = {}

    def subscribe(self, store_id: int) -> asyncio.Queue:
        queue = asyncio.Queue()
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
        for queue in self._channels.get(store_id, set()):
            queue.put_nowait(event)

event_bus = EventBus()  # singleton
```

### SSE Streaming Endpoint Pattern

```python
async def order_stream(store_id: int):
    queue = event_bus.subscribe(store_id)
    try:
        while True:
            event = await queue.get()
            yield f"event: {event.type}\ndata: {json.dumps(event.data)}\n\n"
    except asyncio.CancelledError:
        pass
    finally:
        event_bus.unsubscribe(store_id, queue)

@router.get("/orders/stream")
async def sse_stream(store_id: int, user = Depends(require_role(["admin"]))):
    return StreamingResponse(
        order_stream(store_id),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive"},
    )
```

**Design Decisions**:
- Unlimited queue (no backpressure limit) - adequate for medium scale
- Queue cleanup on client disconnect via finally block
- Singleton EventBus instance shared across all request handlers

---

## 2. Transactional Session Complete Pattern

### Atomic Archive + Delete + Close

```python
async def complete_session(self, store_id: int, table_id: int):
    session = self._db_session  # SQLAlchemy session

    # All operations within same session = same transaction
    active = await self._session_repo.get_active(store_id, table_id)
    if not active:
        raise NotFoundError("No active session")

    # 1. Collect orders + items
    orders = await self._order_repo.list_by_session(active.id)

    # 2. Serialize to JSON
    order_data = self._serialize_session(orders, table)

    # 3. Insert history record
    history = OrderHistory(
        store_id=store_id,
        table_id=table_id,
        session_id=active.id,
        order_data=order_data,
        session_started_at=active.started_at,
        session_completed_at=datetime.now(UTC),
    )
    session.add(history)

    # 4. Delete orders (CASCADE deletes items)
    for order in orders:
        await session.delete(order)

    # 5. Close session
    active.completed_at = datetime.now(UTC)

    # Commit handled by get_db_session dependency (auto-commit)
    # Rollback handled automatically on exception

    # 6. Publish SSE event (after implicit commit)
    event_bus.publish(store_id, SSEEvent("session_completed", {...}))
```

**Key**: All DB operations share the same AsyncSession, so they're in one transaction. The `get_db_session` dependency auto-commits on success, auto-rollbacks on exception.

---

## 3. Cursor-Based Pagination Pattern

### Implementation

```python
class PaginationParams:
    def __init__(self, cursor: int | None = None, limit: int = 20):
        self.cursor = cursor
        self.limit = min(limit, 100)  # cap at 100

async def list_orders(store_id, params: PaginationParams):
    query = select(Order).where(
        Order.store_id == store_id,
        Order.is_deleted == False,
    )
    if params.cursor:
        query = query.where(Order.id < params.cursor)

    query = query.order_by(Order.id.desc()).limit(params.limit + 1)
    results = await session.execute(query)
    items = list(results.scalars().all())

    has_next = len(items) > params.limit
    if has_next:
        items = items[:params.limit]

    next_cursor = items[-1].id if has_next else None
    return {"items": items, "next_cursor": next_cursor}
```

**Design**:
- Fetch limit + 1 to detect if more pages exist
- Cursor = last item's ID (stable, no skipping on inserts)
- Order by ID DESC (most recent first)
- Response includes `next_cursor` (null if last page)

---

## 4. Service Dependency Injection Pattern (Unit 2)

### Repository and Service Factories

```python
# Each module follows the same DI pattern:

async def get_menu_repository(
    session: AsyncSession = Depends(get_db_session),
) -> MenuRepository:
    return MenuRepository(session)

async def get_menu_service(
    repo: MenuRepository = Depends(get_menu_repository),
) -> MenuService:
    return MenuService(repo)

# Order service needs multiple repos:
async def get_order_service(
    session: AsyncSession = Depends(get_db_session),
) -> OrderService:
    return OrderService(
        order_repo=OrderRepository(session),
        session_repo=TableSessionRepository(session),
        menu_repo=MenuRepository(session),
        db_session=session,
    )
```

**Key**: OrderService receives the raw session for transaction control during session complete.
