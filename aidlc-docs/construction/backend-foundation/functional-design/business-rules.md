# Business Rules - Unit 1: Backend Foundation

## BR-01: Multi-Tenant Data Isolation

**Rule**: All data access MUST be scoped by `store_id`.

- Every database query MUST include `WHERE store_id = :store_id`
- The `store_id` MUST come from the authenticated JWT token, NOT from URL parameters alone
- URL `store_id` parameter is validated against JWT `store_id` (middleware check)
- A mismatch between URL and JWT store_id results in 403 Forbidden
- No cross-store data leakage is permitted at any layer

---

## BR-02: Authentication Rules

### BR-02a: Admin Authentication
- Admin identified by unique combination of (store_id, username)
- Password verified against bcrypt hash (12 rounds)
- Successful login returns JWT with role="admin"
- Failed login increments attempt counter for rate limiting

### BR-02b: Table Tablet Authentication
- Table identified by unique combination of (store_id, table_number)
- Password verified against bcrypt hash (12 rounds)
- Successful login returns JWT with role="tablet"
- Failed login increments attempt counter for rate limiting

### BR-02c: Session Duration
- All JWT tokens expire after 16 hours (57,600 seconds)
- No token refresh mechanism - re-login required after expiry
- Token is stateless - no server-side session storage

---

## BR-03: Rate Limiting (Progressive Delay)

**Rule**: Login endpoints enforce progressive delay after consecutive failures.

| Consecutive Failures | Delay Before Next Attempt |
|---------------------|--------------------------|
| 0-2 | None |
| 3 | 1 second |
| 4 | 2 seconds |
| 5 | 5 seconds |
| 6 | 10 seconds |
| 7 | 15 seconds |
| 8 | 30 seconds |
| 9 | 60 seconds |
| 10+ | Locked for 15 minutes |

- Successful login resets the failure counter
- Counter auto-resets after 15 minutes of no attempts
- Rate limit identifier format: `store:{store_id}:admin:{username}` or `store:{store_id}:table:{table_number}`
- Response includes `Retry-After` header when blocked

---

## BR-04: Table Session Lifecycle

### BR-04a: Session Start
- A new session is created automatically when the first order is placed on a table with no active session
- Only one active session per table at any time (completed_at IS NULL)
- Session records the start time

### BR-04b: Session Complete (Service Complete)
- Triggered by admin action only
- Requires active session on the table
- Execution steps (ALL within a single transaction):
  1. Serialize all non-deleted orders + items for the session into JSON
  2. Insert OrderHistory record(s) with serialized data
  3. Hard-delete OrderItems for session orders (CASCADE from Order delete)
  4. Hard-delete Orders for the session
  5. Set session `completed_at` to current timestamp
- If any step fails, entire transaction rolls back
- After completion, table is ready for a new session

### BR-04c: Session Constraints
- Cannot complete a session that is already completed
- Cannot create orders on a completed session
- Only the most recent active session is valid for new orders

---

## BR-05: Order Number Generation

**Rule**: Order numbers follow the format `YYYYMMDD-NNN`.

- `YYYYMMDD`: Current date in UTC
- `NNN`: Zero-padded 3-digit sequential number per store per day
- Sequence resets to 001 at the start of each new day (UTC)
- Generation algorithm:
  1. Count existing orders for store_id on current UTC date
  2. Next number = count + 1
  3. Format: `{date}-{number:03d}`
- Example: First order on 2026-04-08 = `20260408-001`, second = `20260408-002`
- If >999 orders per day, extend to 4 digits (20260408-1000)

---

## BR-06: Order Status Transitions

**Rule**: Order status follows a strict forward-only progression.

```
pending --> preparing --> completed
```

- Valid transitions:
  - `pending` → `preparing`
  - `preparing` → `completed`
- Invalid transitions (rejected with 400):
  - `preparing` → `pending` (no backward)
  - `completed` → `preparing` (no backward)
  - `completed` → `pending` (no backward)
- Deleted orders (is_deleted=TRUE) cannot have their status changed

---

## BR-07: Order Deletion (Admin Override)

**Rule**: Orders are soft-deleted, not hard-deleted.

- Set `is_deleted = TRUE` on the Order record
- Soft-deleted orders are excluded from:
  - Customer order history queries
  - Admin dashboard active order display
  - Table total amount calculations
- Soft-deleted orders are retained for audit purposes
- Only admin role can delete orders
- Deletion triggers SSE event (`order_deleted`) to admin dashboard

---

## BR-08: Menu Item Soft-Delete

**Rule**: Menu items are soft-deleted to preserve order history references.

- Set `is_deleted = TRUE` on the MenuItem record
- Soft-deleted items are excluded from:
  - Customer menu browsing
  - Admin menu listing (unless explicitly showing deleted)
- Soft-deleted items remain accessible via:
  - OrderItem foreign key references (historical orders)
- MenuItem name and price are also snapshotted into OrderItem at order creation time as additional safeguard

---

## BR-09: Data Retention

### BR-09a: Order History Retention
- OrderHistory records are retained for 30 days from `created_at`
- Records older than 30 days are eligible for cleanup
- Cleanup is a scheduled operation (not triggered by user action)

### BR-09b: Login Attempt Retention
- LoginAttempt records are retained for 24 hours from `attempted_at`
- Records older than 24 hours can be purged

---

## BR-10: Input Validation Rules

### Entity-Specific Validation

| Entity | Field | Validation Rule |
|--------|-------|----------------|
| Store | name | Required, 1-100 characters |
| Store | address | Optional, max 255 characters |
| Store | phone | Optional, max 20 characters |
| Store | business_hours | Optional, max 100 characters |
| Admin | username | Required, 3-50 characters, alphanumeric + underscore |
| Admin | password | Required, 8-72 characters |
| Table | table_number | Required, positive integer |
| Table | password | Required, 8-72 characters |
| Category | name | Required, 1-50 characters |
| Category | display_order | Required, non-negative integer |
| MenuItem | name | Required, 1-100 characters |
| MenuItem | price | Required, integer >= 0 |
| MenuItem | description | Optional, max 1000 characters |
| MenuItem | image_url | Optional, max 500 characters, valid URL format |
| MenuItem | display_order | Required, non-negative integer |
| Order | items | Required, non-empty array |
| OrderItem | menu_item_id | Required, must reference existing active MenuItem |
| OrderItem | quantity | Required, integer >= 1 |

### General Validation Rules
- All string inputs trimmed of leading/trailing whitespace
- All IDs must be positive integers
- Request body size limit: 1MB
- JSON content type required for all POST/PUT requests

---

## BR-11: Role-Based Access Control

| Endpoint Pattern | Admin | Tablet | Public |
|-----------------|-------|--------|--------|
| POST /auth/*/login | | | YES |
| POST /auth/token/verify | YES | YES | |
| POST /auth/logout | YES | YES | |
| GET /stores/* | YES | | |
| */tables/* (management) | YES | | |
| GET /menu/* (browsing) | YES | YES | |
| */menu/* (management) | YES | | |
| POST /orders (create) | | YES | |
| GET /orders (list) | YES | YES | |
| PUT /orders/*/status | YES | | |
| DELETE /orders/* | YES | | |
| GET /orders/stream (SSE) | YES | | |

- Tablet role: Can browse menus, create orders, view own session orders
- Admin role: Full access to all store-scoped operations
- Public: Login endpoints only
