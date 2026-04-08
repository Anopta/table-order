# Application Design - Consolidated

## 1. Architecture Overview

**Pattern**: Layered architecture (Router → Service → Repository → Database) with feature-based modules

```
+---------------------------------------------------------------+
|                        React Frontend                          |
|  (TypeScript + Redux Toolkit)                                  |
|                                                                |
|  /customer/*              /admin/*                             |
|  - Menu Browsing          - Login                              |
|  - Cart (localStorage)    - Order Dashboard (SSE)              |
|  - Order Submission       - Table Management                   |
|  - Order History          - Menu Management (S3 upload)        |
+---------------------------------------------------------------+
         |  REST API (HTTPS + JWT)       |  SSE (text/event-stream)
         v                               v
+---------------------------------------------------------------+
|                     FastAPI Backend                             |
|  (Python, Uvicorn, async)                                      |
|                                                                |
|  Middleware: CORS, Security Headers, Auth, Rate Limit, Logging |
|                                                                |
|  +----------+ +----------+ +--------+ +-------+ +----------+  |
|  | Auth     | | Store    | | Table  | | Menu  | | Order    |  |
|  | Module   | | Module   | | Module | | Module| | Module   |  |
|  +----------+ +----------+ +--------+ +-------+ +----------+  |
|       |            |            |          |          |         |
|  +----------+ +----------+ +--------+ +-------+ +----------+  |
|  | Auth     | | Store    | | Table  | | Menu  | | Order    |  |
|  | Service  | | Service  | | Service| | Svc   | | Service  |  |
|  +----------+ +----------+ +--------+ +-------+ +----------+  |
|       |            |            |          |          |         |
|  +----------+ +----------+ +--------+ +-------+ +----------+  |
|  | Auth     | | Store    | | Table/ | | Menu  | | Order    |  |
|  | Repo     | | Repo     | | Session| | Repo  | | Repo     |  |
|  |          | |          | | Repo   | |       | |          |  |
|  +----------+ +----------+ +--------+ +-------+ +----------+  |
+---------------------------------------------------------------+
         |                    |                    |
         v                    v                    v
+----------------+  +------------------+  +----------------+
|   MySQL (RDS)  |  |   AWS S3         |  |  SSE EventBus  |
|   - 9 tables   |  |   - Menu images  |  |  - In-memory   |
|   - TLS        |  |   - Pre-signed   |  |  - Per-store   |
|   - Encrypted  |  |     URLs         |  |    pub/sub     |
+----------------+  +------------------+  +----------------+
```

## 2. Key Design Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Backend architecture | Layered + feature modules | Clear separation of concerns, testable |
| Frontend state | Redux Toolkit | Robust for complex state (orders, SSE, multi-view) |
| SSE scope | Per-store | Simpler client management, adequate for medium scale |
| S3 upload | Pre-signed URLs | No file data through backend, reduces server load |
| DB migrations | Alembic | Standard for SQLAlchemy/FastAPI, version-controlled |
| Auth strategy | JWT for both (different payloads) | Unified auth middleware, role-based access control |

## 3. Components Summary

### Backend (6 modules)
1. **Auth Module** - Admin and tablet JWT authentication, bcrypt hashing, rate limiting
2. **Store Module** - Store data access, multi-tenant isolation
3. **Table Module** - Table CRUD, session lifecycle (start/complete), order archival
4. **Menu Module** - Category and item CRUD, S3 pre-signed URL generation, display ordering
5. **Order Module** - Order creation/status/deletion, SSE streaming, session-scoped queries
6. **Common/Core** - DB sessions, middleware stack, error handling, structured logging

### Frontend (3 component groups)
7. **Customer Views** - Auto-login, menu browsing, cart, ordering, order history
8. **Admin Views** - Login, order dashboard, table management, menu management
9. **Shared Components** - Redux store, API client, SSE hook, UI primitives, route guards

### Infrastructure (3 components)
10. **MySQL (RDS)** - 9 entity tables, Alembic migrations, TLS, encryption at rest
11. **AWS S3** - Menu images, pre-signed URLs, encryption, no public access
12. **EC2** - Application server (FastAPI + static React build)

## 4. API Endpoints Summary

| Module | Endpoints | Auth |
|--------|-----------|------|
| Auth | 4 (login admin, login table, verify, logout) | Public (login), Protected (verify/logout) |
| Store | 1 (get store) | Admin |
| Table | 7 (CRUD + complete session + history) | Admin (management), Tablet (read) |
| Menu | 10 (category CRUD + item CRUD + reorder + upload URL) | Admin (write), Tablet (read) |
| Order | 6 (create + list + get + status + delete + SSE stream) | Admin (management), Tablet (create/read) |
| **Total** | **28 endpoints** | |

## 5. Database Entities

| Entity | Purpose | Key Fields |
|--------|---------|------------|
| Store | Multi-tenant store | id, name, address |
| Admin | Store admin account | id, store_id, username, password_hash |
| Table | Physical table | id, store_id, table_number, password_hash |
| TableSession | Dining session | id, table_id, started_at, completed_at |
| Category | Menu category | id, store_id, name, display_order |
| MenuItem | Menu item | id, category_id, store_id, name, price, description, image_url, display_order |
| Order | Active order | id, store_id, table_id, session_id, order_number, total_amount, status, created_at |
| OrderItem | Order line item | id, order_id, menu_item_id, name, quantity, unit_price |
| OrderHistory | Archived order | id, store_id, table_id, session_id, order_data (JSON), completed_at |

## 6. Security Architecture

### Authentication Flow
- Admin: `POST /auth/admin/login` → JWT (role=admin, exp=16h)
- Tablet: `POST /auth/table/login` → JWT (role=tablet, exp=16h)
- All protected endpoints validate JWT + check role + verify store_id ownership

### Multi-Tenant Isolation
- Every query filtered by `store_id` from JWT token
- URL `store_id` validated against JWT `store_id` (prevent IDOR)
- No cross-store data leakage possible at repository layer

### Middleware Stack (order of execution)
1. CORS (restrictive origins)
2. Security Headers (CSP, HSTS, X-Content-Type-Options, X-Frame-Options, Referrer-Policy)
3. Request ID generation
4. Rate limiting (login endpoints)
5. JWT authentication
6. Store isolation verification
7. Global error handler

## 7. Real-Time Architecture (SSE)

```
OrderService.create_order()
  --> EventBus.publish(store_id, OrderCreatedEvent)
    --> All subscribed admin clients for store_id receive event
    --> Admin dashboard updates order grid in real-time

EventBus: In-memory Dict[store_id, Set[AsyncQueue]]
  - subscribe(store_id) → AsyncQueue (on SSE connect)
  - unsubscribe(store_id, queue) (on SSE disconnect)
  - publish(store_id, event) → fan-out to all queues
```

Event types: `order_created`, `order_updated`, `order_deleted`

## 8. Detailed Design References

- **Components**: [components.md](components.md)
- **Methods**: [component-methods.md](component-methods.md)
- **Services**: [services.md](services.md)
- **Dependencies**: [component-dependency.md](component-dependency.md)
