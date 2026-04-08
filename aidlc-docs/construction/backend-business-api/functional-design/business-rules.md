# Business Rules - Unit 2: Backend Business API

## BR-U2-01: Category Deletion Protection
- Category cannot be deleted if it has active (non-deleted) menu items
- Return 409 ConflictError with clear message
- Admin must soft-delete or reassign items first

## BR-U2-02: Menu Item Soft-Delete
- Menu items are never hard-deleted; set is_deleted = TRUE
- Soft-deleted items excluded from all customer-facing queries
- Soft-deleted items remain referenced by existing OrderItem records
- Name and price are also snapshotted in OrderItem at order creation time

## BR-U2-03: Menu Display Order
- Items within a category sorted by display_order ASC
- Categories sorted by display_order ASC
- Reorder operation accepts a list of {item_id, display_order} pairs
- All items in reorder request must belong to the same store

## BR-U2-04: Table Deletion Protection
- Table cannot be deleted if it has an active session (completed_at IS NULL)
- Admin must complete the session first

## BR-U2-05: Session Auto-Start
- When a customer places the first order on a table with no active session, a new session is automatically created
- No explicit "start session" action required
- Only one active session per table at any time

## BR-U2-06: Session Complete Transaction
- Session complete is an atomic operation (single database transaction)
- Steps within transaction:
  1. Collect all non-deleted orders + items for session
  2. Serialize into ONE OrderHistory record (combined JSON)
  3. Hard-delete OrderItems (CASCADE from Order delete)
  4. Hard-delete Orders for session
  5. Set session.completed_at = NOW()
- If any step fails, entire transaction rolls back
- Publishes SSE event after commit

## BR-U2-07: Order History Archival Format
- One OrderHistory record per session (not per order)
- JSON blob contains all orders with items, table number, total session amount, order count
- Original Order/OrderItem records are hard-deleted after archival

## BR-U2-08: Order Creation Validation
- Items array must be non-empty
- Each menu_item_id must reference an active (non-deleted) MenuItem
- Quantity must be >= 1
- Total amount calculated server-side (not trusted from client)
- Name and unit_price snapshotted from MenuItem at order creation time

## BR-U2-09: Order Number Generation
- Format: YYYYMMDD-NNN (e.g., 20260408-001)
- Sequential per store per UTC day, zero-padded to 3 digits
- If >999 orders/day, extends to 4 digits
- Count = existing orders for store on current UTC date + 1

## BR-U2-10: Order Status Transitions
- Forward-only: pending → preparing → completed
- Invalid transitions return 400 ValidationError
- Deleted orders (is_deleted=TRUE) cannot have status changed

## BR-U2-11: Order Soft-Delete
- Admin sets is_deleted = TRUE
- Soft-deleted orders excluded from customer queries and dashboard active view
- Publishes SSE order_deleted event

## BR-U2-12: Admin Dashboard Sorting
- Orders sorted most recent first (created_at DESC)
- Applies to both admin dashboard listing and table detail view

## BR-U2-13: Customer Order Visibility
- Tablet role can only see orders from their current active session
- Session_id from JWT or active session lookup used to filter
- Completed session orders are not visible (already archived)

## BR-U2-14: SSE Connection Lifecycle
- One SSE connection per admin session, scoped to store_id
- EventBus uses in-memory async queues (no external broker)
- On disconnect: queue automatically cleaned up
- Events fan out to all subscribed admins for the store
- 4 event types: order_created, order_updated, order_deleted, session_completed

## BR-U2-15: S3 Image Upload
- Pre-signed URLs expire in 5 minutes (300 seconds)
- Allowed content types: image/jpeg, image/png, image/webp
- Image key format: {store_id}/menu/{uuid}.{extension}
- Upload is direct from browser to S3 (not through backend)
