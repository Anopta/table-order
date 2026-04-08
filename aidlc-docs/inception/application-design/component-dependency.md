# Component Dependencies

## Backend Dependency Matrix

```
+------------------+-------+-------+-------+------+-------+--------+--------+-----+
| Component        | Auth  | Store | Table | Menu | Order | SSE    | S3     | DB  |
|                  | Svc   | Svc   | Svc   | Svc  | Svc   | Bus    | Client |     |
+------------------+-------+-------+-------+------+-------+--------+--------+-----+
| Auth Router      |  USE  |       |       |      |       |        |        |     |
| Store Router     |       |  USE  |       |      |       |        |        |     |
| Table Router     |       |       |  USE  |      |       |        |        |     |
| Menu Router      |       |       |       | USE  |       |        |        |     |
| Order Router     |       |       |       |      |  USE  |        |        |     |
+------------------+-------+-------+-------+------+-------+--------+--------+-----+
| AuthService      |       |       |       |      |       |        |        |     |
|  -> AuthRepo     |       |       |       |      |       |        |        | USE |
+------------------+-------+-------+-------+------+-------+--------+--------+-----+
| StoreService     |       |       |       |      |       |        |        |     |
|  -> StoreRepo    |       |       |       |      |       |        |        | USE |
+------------------+-------+-------+-------+------+-------+--------+--------+-----+
| TableService     |       |       |       |      |       |        |        |     |
|  -> TableRepo    |       |       |       |      |       |        |        | USE |
|  -> SessionRepo  |       |       |       |      |       |        |        | USE |
|  -> OrderRepo    |       |       |       |      |       |        |        | USE |
+------------------+-------+-------+-------+------+-------+--------+--------+-----+
| MenuService      |       |       |       |      |       |        |  USE   |     |
|  -> MenuRepo     |       |       |       |      |       |        |        | USE |
+------------------+-------+-------+-------+------+-------+--------+--------+-----+
| OrderService     |       |       |       |      |       |  USE   |        |     |
|  -> OrderRepo    |       |       |       |      |       |        |        | USE |
|  -> SessionRepo  |       |       |       |      |       |        |        | USE |
|  -> MenuRepo     |       |       |       |      |       |        |        | USE |
+------------------+-------+-------+-------+------+-------+--------+--------+-----+
```

## Communication Patterns

### Frontend → Backend (REST API)
```
+-------------------+          HTTPS/REST          +-------------------+
|                   | ---------------------------> |                   |
|   React Frontend  |          JWT Bearer          |   FastAPI Backend  |
|   (Browser)       | <--------------------------- |   (EC2/Uvicorn)   |
|                   |          JSON Response        |                   |
+-------------------+                              +-------------------+
```

- All API calls use HTTPS with JWT Bearer token in Authorization header
- Request/response format: JSON
- Content-Type: application/json

### Frontend → Backend (SSE)
```
+-------------------+        GET /orders/stream     +-------------------+
|   Admin Dashboard | ---------------------------> |   FastAPI Backend  |
|   (Browser)       |        text/event-stream      |                   |
|                   | <~~~~~~~~~~~~~~~~~~~~~~~~~~~ |   SSE EventBus    |
|                   |     Server-Sent Events        |                   |
+-------------------+                              +-------------------+
```

- Single long-lived HTTP connection per admin session
- Events: `order_created`, `order_updated`, `order_deleted`
- Auto-reconnect on disconnect (EventSource API handles this)
- Scoped per store_id

### Frontend → S3 (Direct Upload)
```
+-------------------+    1. Request pre-signed URL  +-------------------+
|   Admin UI        | ---------------------------> |   FastAPI Backend  |
|   (Browser)       | <--------------------------- |                   |
|                   |    2. Return upload_url        |                   |
|                   |                              +-------------------+
|                   |    3. PUT image file
|                   | ---------------------------> +-------------------+
|                   |                              |   AWS S3 Bucket   |
|                   | <--------------------------- |                   |
|                   |    4. 200 OK                  +-------------------+
+-------------------+
```

### Backend → Database
```
+-------------------+       SQLAlchemy ORM         +-------------------+
|   FastAPI Backend | ---------------------------> |   MySQL (RDS)     |
|   (Services)      |       Connection Pool        |                   |
|                   | <--------------------------- |   TLS Enforced    |
+-------------------+                              +-------------------+
```

- SQLAlchemy async engine with connection pooling
- All connections use TLS
- Alembic manages schema migrations

---

## Data Flow: Order Creation (End-to-End)

```
Customer Tablet          FastAPI Backend              MySQL DB           Admin Dashboard
     |                        |                         |                      |
     |  1. POST /orders       |                         |                      |
     | ---------------------> |                         |                      |
     |                        |  2. Validate JWT        |                      |
     |                        |  3. Get/create session  |                      |
     |                        | ----------------------> |                      |
     |                        | <---------------------- |                      |
     |                        |  4. Validate menu items |                      |
     |                        | ----------------------> |                      |
     |                        | <---------------------- |                      |
     |                        |  5. Insert order+items  |                      |
     |                        | ----------------------> |                      |
     |                        | <---------------------- |                      |
     |  6. Return order       |                         |                      |
     | <--------------------- |                         |                      |
     |                        |  7. Publish SSE event   |                      |
     |                        | -------------------------------------------> |
     |                        |                         |  8. Update dashboard |
     |                        |                         |                      |
```

## Data Flow: Table Session Complete (End-to-End)

```
Admin Dashboard          FastAPI Backend              MySQL DB
     |                        |                         |
     |  1. POST /complete     |                         |
     | ---------------------> |                         |
     |                        |  2. Begin transaction   |
     |                        |  3. Get active session  |
     |                        | ----------------------> |
     |                        |  4. Copy to history     |
     |                        | ----------------------> |
     |                        |  5. Delete active orders|
     |                        | ----------------------> |
     |                        |  6. Close session       |
     |                        | ----------------------> |
     |                        |  7. Commit transaction  |
     |  8. Return success     |                         |
     | <--------------------- |                         |
     |                        |  9. Publish SSE event   |
     |                        | ----------------------> |
     |                        |                         |
```

---

## Frontend Component Dependency Tree

```
App (Router)
+-- /customer/*
|   +-- CustomerLayout
|       +-- AutoLoginGuard (checks stored JWT)
|       +-- MenuPage
|       |   +-- CategoryNav
|       |   +-- MenuItemCard (x N)
|       |   +-- CartFloatingButton
|       +-- CartPage
|       |   +-- CartItemRow (x N)
|       |   +-- CartSummary
|       |   +-- OrderConfirmButton
|       +-- OrderSuccessPage
|       +-- OrderHistoryPage
|           +-- OrderCard (x N)
|
+-- /admin/*
    +-- AdminLoginPage
    +-- AdminLayout (auth-protected)
        +-- OrderDashboard
        |   +-- TableCard (x N)
        |   |   +-- OrderPreview (x N)
        |   |   +-- TableActions (complete session, view history)
        |   +-- OrderDetailModal
        |   +-- SSEConnectionManager
        +-- MenuManagementPage
        |   +-- CategoryList
        |   +-- MenuItemForm (create/edit)
        |   +-- ImageUploader (S3 pre-signed)
        +-- TableManagementPage
            +-- TableSetupForm
            +-- TableList
```

## Redux Store Structure

```
store
+-- auth
|   +-- token: string | null
|   +-- role: "admin" | "tablet" | null
|   +-- storeId: string | null
|   +-- tableId: string | null (tablet only)
|   +-- isAuthenticated: boolean
|   +-- loading: boolean
|
+-- menu
|   +-- categories: Category[]
|   +-- items: MenuItem[]
|   +-- loading: boolean
|
+-- cart (persisted to localStorage)
|   +-- items: CartItem[]
|   +-- totalAmount: number
|
+-- orders
|   +-- list: Order[]
|   +-- sseConnected: boolean
|   +-- loading: boolean
|
+-- tables (admin only)
    +-- list: Table[]
    +-- loading: boolean
```
