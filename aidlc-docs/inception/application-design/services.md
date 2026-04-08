# Service Layer Design

## Service Architecture Overview

All services follow the layered pattern: **Router → Service → Repository → Database**

Services are responsible for business logic orchestration. Routers handle HTTP concerns (request parsing, response formatting). Repositories handle data access.

---

## 1. AuthService

**Purpose**: Centralized authentication and authorization logic

**Orchestration Pattern**:
```
Router (POST /auth/admin/login)
  → AuthService.authenticate_admin()
    → AuthRepository.get_admin_by_username()
    → AuthRepository.get_login_attempts()  (rate limit check)
    → verify password (bcrypt)
    → generate JWT token
    → AuthRepository.record_login_attempt()
  ← Return JWT token
```

**Key Design Decisions**:
- Both admin and table tablet use JWT tokens with different payloads:
  - Admin JWT payload: `{ sub: admin_id, store_id, role: "admin", exp: +16h }`
  - Tablet JWT payload: `{ sub: table_id, store_id, table_number, role: "tablet", exp: +16h }`
- Rate limiting tracked per `store_id:username` or `store_id:table_id` key
- JWT secret stored in environment variable, never hardcoded
- Token validation middleware applied globally, with route-level role checks

**Dependencies**: AuthRepository, bcrypt, JWT library

---

## 2. StoreService

**Purpose**: Store data access with multi-tenant isolation

**Orchestration Pattern**:
```
Router (GET /stores/{store_id})
  → Auth middleware (verify JWT, extract store_id)
  → StoreService.get_store()
    → StoreRepository.get_by_id()
    → Verify requesting user belongs to this store
  ← Return store data
```

**Key Design Decisions**:
- All service methods receive `store_id` from JWT token (not URL parameter) for security
- URL `store_id` is validated against JWT `store_id` to prevent IDOR attacks
- Store-scoped queries are the foundation of multi-tenant isolation

**Dependencies**: StoreRepository

---

## 3. TableService

**Purpose**: Table management and session lifecycle orchestration

**Orchestration Pattern (Session Complete)**:
```
Router (POST /tables/{table_id}/complete-session)
  → Auth middleware (verify admin role)
  → TableService.complete_session()
    → TableSessionRepository.get_active_session()
    → OrderRepository.archive_session_orders(session_id)
      → Copy orders to OrderHistory table
      → Delete active orders for session
    → TableSessionRepository.close_session(session_id)
  ← Return success
```

**Key Design Decisions**:
- Session starts implicitly on first order (no explicit start action)
- Session close is a transactional operation (archive + delete + close must all succeed or all rollback)
- Past history queries filter by `store_id` and `table_id` with optional date range
- Table passwords are hashed (bcrypt) same as admin passwords

**Dependencies**: TableRepository, TableSessionRepository, OrderRepository

---

## 4. MenuService

**Purpose**: Menu and category management with S3 integration

**Orchestration Pattern (Create Item with Image)**:
```
Step 1: Get pre-signed URL
  Router (POST /menu/upload-url)
    → MenuService.generate_upload_url()
      → S3Client.generate_presigned_url(bucket, key, expiry=300s)
    ← Return { upload_url, image_url }

Step 2: Frontend uploads image directly to S3 using upload_url

Step 3: Create menu item with image_url
  Router (POST /menu/items)
    → MenuService.create_item(data with image_url)
      → Validate required fields and price range
      → MenuRepository.create_item()
    ← Return created item
```

**Key Design Decisions**:
- S3 pre-signed URLs expire in 5 minutes (300s)
- Image URL format: `https://{bucket}.s3.{region}.amazonaws.com/{store_id}/menu/{uuid}.{ext}`
- Menu items have a `display_order` integer field for custom sorting
- Category deletion fails if menu items exist in that category (referential integrity)

**Dependencies**: MenuRepository, S3Client

---

## 5. OrderService

**Purpose**: Order lifecycle management and real-time streaming

**Orchestration Pattern (Create Order)**:
```
Router (POST /orders)
  → Auth middleware (verify tablet role, extract store_id + table_id)
  → OrderService.create_order()
    → TableSessionRepository.get_active_session()
      → If no active session: create new session
    → For each item: MenuRepository.get_item() (validate exists and get price)
    → Calculate total amount
    → OrderRepository.create(order + items)
    → Publish SSE event to store channel
  ← Return order with order_number
```

**Orchestration Pattern (SSE Stream)**:
```
Router (GET /orders/stream)
  → Auth middleware (verify admin role, extract store_id)
  → OrderService.stream_orders(store_id)
    → Register SSE client for store_id channel
    → Yield events as they occur:
      - order_created: new order placed
      - order_updated: status changed
      - order_deleted: order removed
    → On disconnect: unregister client
```

**Key Design Decisions**:
- Order status transitions: Pending → Preparing → Completed (no backward transitions)
- Order deletion by admin removes the order and triggers total recalculation
- SSE events are scoped per store (one connection receives all table updates)
- SSE uses in-memory pub/sub (adequate for medium scale, 1-5 stores)
- Order number format: auto-incrementing per store per day (e.g., ORD-001, ORD-002)
- Session is automatically created on first order if none exists

**Dependencies**: OrderRepository, TableSessionRepository, MenuRepository, SSE EventBus

---

## 6. SSE EventBus (Internal Service)

**Purpose**: In-memory pub/sub for real-time event distribution

**Design**:
```
EventBus
  - channels: Dict[store_id, Set[AsyncQueue]]
  - subscribe(store_id) → AsyncQueue
  - unsubscribe(store_id, queue) → None
  - publish(store_id, event) → None (fans out to all subscribers)
```

**Key Design Decisions**:
- Simple in-memory implementation (no Redis/external broker needed at medium scale)
- Each SSE client gets its own async queue
- Events are typed: `OrderCreatedEvent`, `OrderUpdatedEvent`, `OrderDeletedEvent`
- If a client disconnects, their queue is cleaned up automatically

**Dependencies**: None (standalone utility)

---

## Cross-Cutting Services

### 7. Middleware Stack

Applied in order on every request:

1. **CORS Middleware** - Restrictive origin whitelist
2. **Security Headers Middleware** - CSP, HSTS, X-Content-Type-Options, X-Frame-Options, Referrer-Policy
3. **Request ID Middleware** - Generate unique request ID for structured logging
4. **Rate Limit Middleware** - Per-endpoint rate limiting on public routes (login)
5. **Auth Middleware** - JWT validation, role extraction (skip for public routes)
6. **Store Isolation Middleware** - Validate store_id in URL matches JWT store_id
7. **Global Error Handler** - Catch all exceptions, return generic error responses, log details

### 8. Structured Logging

- Logger: Python `logging` with JSON formatter
- Fields: timestamp, request_id, log_level, message, store_id, user_id
- Sensitive data filtering: passwords, tokens, PII excluded from logs
- Output: stdout (collected by CloudWatch agent or similar)
