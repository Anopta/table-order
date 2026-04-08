# Business Logic Model - Unit 2: Backend Business API

## 1. Store Module

### 1.1 Get Store
```
Input: store_id (from JWT via verify_store_access)
  |
  v
StoreRepository.get_by_id(store_id)
  |-- NOT FOUND --> 404 NotFoundError
  |
  v
Return Store data (id, name, address, phone, business_hours)
```

---

## 2. Menu Module

### 2.1 List Categories
```
Input: store_id
  |
  v
MenuRepository.list_categories(store_id)
  → ORDER BY display_order ASC
  |
  v
Return List[Category]
```

### 2.2 Create Category
```
Input: store_id, { name, display_order }
  |
  v
Validate: name (1-50 chars), display_order >= 0
  |
  v
Check duplicate: MenuRepository.get_category_by_name(store_id, name)
  |-- EXISTS --> 409 ConflictError("Category name already exists")
  |
  v
MenuRepository.create_category(store_id, data)
  |
  v
Return created Category
```

### 2.3 Update Category
```
Input: store_id, category_id, { name?, display_order? }
  |
  v
MenuRepository.get_category(store_id, category_id)
  |-- NOT FOUND --> 404 NotFoundError
  |
  v
If name changed: check duplicate name for store
  |-- DUPLICATE --> 409 ConflictError
  |
  v
MenuRepository.update_category(category_id, data)
  |
  v
Return updated Category
```

### 2.4 Delete Category
```
Input: store_id, category_id
  |
  v
MenuRepository.get_category(store_id, category_id)
  |-- NOT FOUND --> 404 NotFoundError
  |
  v
Check active items: MenuRepository.count_active_items_in_category(category_id)
  |-- COUNT > 0 --> 409 ConflictError("Cannot delete category with active menu items")
  |
  v
MenuRepository.delete_category(category_id)  (hard delete)
  |
  v
Return success
```

### 2.5 List Menu Items
```
Input: store_id, category_id? (optional filter)
  |
  v
MenuRepository.list_items(store_id, category_id)
  → WHERE is_deleted = FALSE
  → ORDER BY display_order ASC
  |
  v
Return List[MenuItem]
```

### 2.6 Create Menu Item
```
Input: store_id, { category_id, name, price, description?, image_url?, display_order }
  |
  v
Validate: name (1-100), price >= 0, description (max 1000), image_url (max 500)
  |
  v
Verify category exists: MenuRepository.get_category(store_id, category_id)
  |-- NOT FOUND --> 404 NotFoundError("Category not found")
  |
  v
MenuRepository.create_item(store_id, data)
  |
  v
Return created MenuItem
```

### 2.7 Update Menu Item
```
Input: store_id, item_id, { name?, price?, description?, category_id?, image_url?, display_order? }
  |
  v
MenuRepository.get_item(store_id, item_id)
  |-- NOT FOUND or is_deleted --> 404 NotFoundError
  |
  v
If category_id changed: verify new category exists
  |
  v
MenuRepository.update_item(item_id, data)
  |
  v
Return updated MenuItem
```

### 2.8 Delete Menu Item (Soft-Delete)
```
Input: store_id, item_id
  |
  v
MenuRepository.get_item(store_id, item_id)
  |-- NOT FOUND or already deleted --> 404 NotFoundError
  |
  v
MenuRepository.soft_delete_item(item_id)
  → SET is_deleted = TRUE
  |
  v
Return success
```

### 2.9 Reorder Menu Items
```
Input: store_id, [ { item_id, display_order } ]
  |
  v
For each item:
  Verify item belongs to store and is not deleted
  |
  v
MenuRepository.batch_update_order(items)
  → UPDATE display_order for each item
  |
  v
Return success
```

### 2.10 Generate S3 Upload URL
```
Input: store_id, { filename, content_type }
  |
  v
Validate: content_type in (image/jpeg, image/png, image/webp)
  |
  v
S3.generate_presigned_upload_url(store_id, filename, content_type)
  → Key: {store_id}/menu/{uuid}.{ext}
  → Expiry: 300 seconds
  |
  v
Return { upload_url, image_url }
```

---

## 3. Table Module

### 3.1 List Tables
```
Input: store_id
  |
  v
TableRepository.list_by_store(store_id)
  → Include active session info (session_id, started_at if completed_at IS NULL)
  → Include current session total order amount (sum of non-deleted orders)
  |
  v
Return List[Table with session summary]
```

### 3.2 Create Table (Setup)
```
Input: store_id, { table_number, password }
  |
  v
Validate: table_number > 0, password (8-72 chars)
  |
  v
Check duplicate: TableRepository.get_by_number(store_id, table_number)
  |-- EXISTS --> 409 ConflictError("Table number already exists")
  |
  v
Hash password (bcrypt, 12 rounds)
  |
  v
TableRepository.create(store_id, data)
  |
  v
Return created Table (exclude password_hash)
```

### 3.3 Update Table
```
Input: store_id, table_id, { table_number?, password? }
  |
  v
TableRepository.get_by_id(store_id, table_id)
  |-- NOT FOUND --> 404
  |
  v
If table_number changed: check duplicate
If password provided: hash new password
  |
  v
TableRepository.update(table_id, data)
  |
  v
Return updated Table
```

### 3.4 Delete Table
```
Input: store_id, table_id
  |
  v
TableRepository.get_by_id(store_id, table_id)
  |-- NOT FOUND --> 404
  |
  v
Check active session:
  |-- ACTIVE SESSION EXISTS --> 409 ConflictError("Complete active session before deleting table")
  |
  v
TableRepository.delete(table_id) (hard delete)
  |
  v
Return success
```

### 3.5 Complete Table Session
```
Input: store_id, table_id
  |
  v
BEGIN TRANSACTION
  |
  v
SessionRepository.get_active_session(store_id, table_id)
  |-- NO ACTIVE SESSION --> 404 NotFoundError("No active session")
  |
  v
Collect all non-deleted orders + items for this session
  |
  v
Serialize into single JSON blob:
  {
    "orders": [
      {
        "order_number": "20260408-001",
        "total_amount": 25000,
        "status": "completed",
        "items": [ { "name": "...", "quantity": 2, "unit_price": 4500 } ],
        "created_at": "2026-04-08T14:30:00Z"
      }
    ],
    "table_number": 5,
    "total_session_amount": 45000,
    "order_count": 3
  }
  |
  v
Create ONE OrderHistory record with:
  - store_id, table_id, session_id
  - order_data = serialized JSON
  - session_started_at = session.started_at
  - session_completed_at = NOW()
  |
  v
Hard-delete all OrderItems for session orders (CASCADE)
Hard-delete all Orders for session
  |
  v
Set session.completed_at = NOW()
  |
  v
COMMIT TRANSACTION
  |
  v
Publish SSE event: { type: "session_completed", table_id, table_number }
  |
  v
Return success
```

### 3.6 Get Table History
```
Input: store_id, table_id, date_from?, date_to?
  |
  v
OrderHistoryRepository.get_history(store_id, table_id, date_from, date_to)
  → ORDER BY created_at DESC
  → Apply date filtering if provided
  |
  v
Return List[OrderHistory]
```

---

## 4. Order Module

### 4.1 Create Order
```
Input: store_id, table_id (from JWT), { items: [{ menu_item_id, quantity }] }
  |
  v
Validate: items array non-empty
  |
  v
Get or create session:
  SessionRepository.get_active_session(store_id, table_id)
  |-- NO SESSION --> SessionRepository.create_session(store_id, table_id)
  |
  v
For each item in request:
  MenuRepository.get_item(store_id, menu_item_id)
  |-- NOT FOUND or is_deleted --> 400 ValidationError("Menu item not available")
  |
  v
Calculate total_amount = sum(quantity * unit_price for each item)
  |
  v
Generate order_number:
  count = OrderRepository.count_today_orders(store_id)
  order_number = f"{today_utc:%Y%m%d}-{count + 1:03d}"
  |
  v
Create Order record with status=PENDING
Create OrderItem records with name/unit_price snapshot from MenuItem
  |
  v
Publish SSE event:
  { type: "order_created", order_id, table_id, table_number, order_number, total_amount, items }
  |
  v
Return created Order with items
```

### 4.2 List Orders
```
Input: store_id, table_id?, session_id?
  |
  v
OrderRepository.list_by_filters(store_id, table_id, session_id)
  → WHERE is_deleted = FALSE
  → If tablet role: filter by session_id (current session only)
  → ORDER BY created_at DESC (most recent first)
  → Include order items
  |
  v
Return List[Order with items]
```

### 4.3 Get Order Detail
```
Input: store_id, order_id
  |
  v
OrderRepository.get_by_id(store_id, order_id)
  |-- NOT FOUND or is_deleted --> 404
  |
  v
Return Order with items
```

### 4.4 Update Order Status
```
Input: store_id, order_id, { status: new_status }
  |
  v
OrderRepository.get_by_id(store_id, order_id)
  |-- NOT FOUND or is_deleted --> 404
  |
  v
Validate transition: VALID_STATUS_TRANSITIONS[current] contains new_status?
  |-- INVALID --> 400 ValidationError("Invalid status transition")
  |
  v
OrderRepository.update_status(order_id, new_status)
  |
  v
Publish SSE event:
  { type: "order_updated", order_id, table_id, status: new_status }
  |
  v
Return updated Order
```

### 4.5 Delete Order (Soft-Delete)
```
Input: store_id, order_id
  |
  v
OrderRepository.get_by_id(store_id, order_id)
  |-- NOT FOUND or already deleted --> 404
  |
  v
OrderRepository.soft_delete(order_id)
  → SET is_deleted = TRUE
  |
  v
Publish SSE event:
  { type: "order_deleted", order_id, table_id }
  |
  v
Return success
```

### 4.6 SSE Stream
```
Input: store_id (from JWT, admin only)
  |
  v
EventBus.subscribe(store_id) → queue
  |
  v
StreamingResponse (text/event-stream):
  LOOP:
    event = await queue.get()
    yield f"event: {event.type}\ndata: {json(event.data)}\n\n"
  |
  ON DISCONNECT:
    EventBus.unsubscribe(store_id, queue)
```

---

## 5. SSE EventBus

### 5.1 Architecture
```
EventBus (singleton)
  channels: Dict[int, Set[asyncio.Queue]]
    key = store_id
    value = set of subscriber queues

  subscribe(store_id) -> queue
    Create new asyncio.Queue
    Add to channels[store_id]
    Return queue

  unsubscribe(store_id, queue)
    Remove queue from channels[store_id]
    If empty, remove key

  publish(store_id, event)
    For each queue in channels[store_id]:
      queue.put_nowait(event)
```

### 5.2 Event Types
```
OrderCreatedEvent:
  type: "order_created"
  data: { order_id, table_id, table_number, order_number, total_amount, items, created_at }

OrderUpdatedEvent:
  type: "order_updated"
  data: { order_id, table_id, status, updated_at }

OrderDeletedEvent:
  type: "order_deleted"
  data: { order_id, table_id }

SessionCompletedEvent:
  type: "session_completed"
  data: { table_id, table_number }
```
