# Units of Work

## Decomposition Strategy
- **Architecture**: Monolithic application, single deployment
- **Units**: 4 units implemented sequentially
- **Directory Structure**: Feature-based

---

## Unit 1: Backend Foundation

**Purpose**: Project scaffolding, database layer, authentication, and cross-cutting infrastructure

**Scope**:
- FastAPI project setup with uvicorn
- SQLAlchemy async engine and session management
- Alembic migration setup and initial migration for all 9 entities
- Database models: Store, Admin, Table, TableSession, Category, MenuItem, Order, OrderItem, OrderHistory
- Auth module: admin login, tablet login, JWT generation/validation, bcrypt hashing, rate limiting
- Common middleware stack: CORS, security headers, request ID, rate limiting, auth, store isolation, global error handler
- Structured logging configuration
- Pydantic schemas for request/response validation
- S3 client configuration
- Environment configuration management

**Deliverables**:
- `backend/` project directory with FastAPI app
- All database models and initial Alembic migration
- Auth endpoints: POST `/api/auth/admin/login`, POST `/api/auth/table/login`, POST `/api/auth/token/verify`, POST `/api/auth/logout`
- Full middleware stack functional
- Unit tests for auth and models

**Code Organization**:
```
backend/
  app/
    main.py                    # FastAPI app entry point
    config.py                  # Environment configuration
    database.py                # SQLAlchemy engine, session
    middleware/
      cors.py
      security_headers.py
      request_id.py
      rate_limit.py
      auth.py
      store_isolation.py
      error_handler.py
    auth/
      router.py                # Auth endpoints
      service.py               # AuthService
      repository.py            # AuthRepository
      schemas.py               # Pydantic models
    models/
      base.py                  # Base model
      store.py
      admin.py
      table.py
      table_session.py
      category.py
      menu_item.py
      order.py
      order_item.py
      order_history.py
    common/
      exceptions.py            # Custom exception classes
      logging.py               # Structured logging setup
      s3.py                    # S3 client
      dependencies.py          # FastAPI dependency injection
  alembic/
    versions/                  # Migration scripts
    env.py
  alembic.ini
  requirements.txt
  tests/
    test_auth/
    test_models/
```

---

## Unit 2: Backend Business API

**Purpose**: All business logic endpoints — store, menu, table, and order management including SSE

**Dependencies**: Unit 1 (models, auth, middleware)

**Scope**:
- Store module: store data retrieval
- Menu module: category CRUD, menu item CRUD, display order management, S3 pre-signed URL generation
- Table module: table CRUD, tablet setup, session lifecycle (start/complete), order archival, past history
- Order module: order creation with validation, status transitions, admin deletion, session-scoped queries, SSE EventBus and streaming endpoint
- Input validation on all endpoints (Pydantic schemas with constraints)

**Deliverables**:
- Store endpoints: GET `/api/stores/{store_id}`
- Menu endpoints: 10 endpoints (category CRUD + item CRUD + reorder + upload URL)
- Table endpoints: 7 endpoints (CRUD + complete session + history)
- Order endpoints: 6 endpoints (create + list + get + status + delete + SSE stream)
- SSE EventBus (in-memory pub/sub)
- Unit tests for all services and repositories

**Code Organization**:
```
backend/
  app/
    store/
      router.py
      service.py
      repository.py
      schemas.py
    menu/
      router.py
      service.py
      repository.py
      schemas.py
    table/
      router.py
      service.py
      repository.py
      schemas.py
    order/
      router.py
      service.py
      repository.py
      schemas.py
      sse.py                   # SSE EventBus
  tests/
    test_store/
    test_menu/
    test_table/
    test_order/
```

---

## Unit 3: Frontend Customer

**Purpose**: Customer-facing tablet ordering interface

**Dependencies**: Unit 1 + Unit 2 (backend API must be functional)

**Scope**:
- React project setup (TypeScript, Redux Toolkit, React Router)
- Shared infrastructure: Redux store, API client (Axios with JWT interceptor), route guards
- Auto-login flow: read stored credentials from localStorage, authenticate, redirect
- Menu browsing: category navigation, card-style menu items, touch-friendly layout (44x44px)
- Cart management: add/remove items, quantity adjustment, total calculation, localStorage persistence
- Order creation: review, confirm, success page (5s redirect), error handling
- Order history: current session orders, status display, pagination

**Deliverables**:
- React app with customer routes (`/customer/*`)
- Redux slices: auth, menu, cart, orders
- API client with JWT interceptor
- All customer-facing pages functional
- Unit tests for Redux slices and key components

**Code Organization**:
```
frontend/
  src/
    app/
      store.ts                 # Redux store configuration
      App.tsx                  # Root with Router
    api/
      client.ts                # Axios instance with JWT interceptor
      auth.ts                  # Auth API calls
      menu.ts                  # Menu API calls
      orders.ts                # Order API calls
    features/
      auth/
        authSlice.ts
        AutoLoginGuard.tsx
      menu/
        menuSlice.ts
        MenuPage.tsx
        CategoryNav.tsx
        MenuItemCard.tsx
      cart/
        cartSlice.ts
        cartMiddleware.ts      # localStorage persistence
        CartPage.tsx
        CartItemRow.tsx
        CartSummary.tsx
      orders/
        orderSlice.ts
        OrderSuccessPage.tsx
        OrderHistoryPage.tsx
        OrderCard.tsx
    components/
      common/
        Button.tsx
        Card.tsx
        Modal.tsx
        Loading.tsx
        ErrorMessage.tsx
    layouts/
      CustomerLayout.tsx
  package.json
  tsconfig.json
  tests/
```

---

## Unit 4: Frontend Admin

**Purpose**: Store admin management interface

**Dependencies**: Unit 3 (shared frontend infrastructure: Redux store, API client, common components)

**Scope**:
- Admin login page (store_id + username + password)
- Order monitoring dashboard: grid layout with per-table cards, SSE real-time updates, order status management, new order highlighting, table filtering
- SSE hook for real-time connection management
- Table management: setup form, session complete, order deletion with confirmation, past history viewer with date filtering
- Menu management: category list, item form (create/edit), image upload via S3 pre-signed URLs
- Admin route guard (role-based)

**Deliverables**:
- Admin routes (`/admin/*`)
- Redux slices: tables (admin-specific)
- SSE connection hook
- All admin-facing pages functional
- S3 image upload component
- Unit tests for admin components and SSE hook

**Code Organization**:
```
frontend/
  src/
    api/
      tables.ts                # Table management API calls
      sse.ts                   # SSE connection helper
    features/
      auth/
        AdminLoginPage.tsx
        AdminAuthGuard.tsx
      dashboard/
        tableSlice.ts
        OrderDashboard.tsx
        TableCard.tsx
        OrderPreview.tsx
        OrderDetailModal.tsx
        TableActions.tsx
        useSSE.ts              # SSE connection hook
      table-management/
        TableManagementPage.tsx
        TableSetupForm.tsx
        TableList.tsx
        PastHistoryModal.tsx
      menu-management/
        MenuManagementPage.tsx
        CategoryList.tsx
        MenuItemForm.tsx
        ImageUploader.tsx
    layouts/
      AdminLayout.tsx
  tests/
```

---

## Implementation Order

```
Unit 1: Backend Foundation
  |
  v
Unit 2: Backend Business API
  |
  v
Unit 3: Frontend Customer
  |
  v
Unit 4: Frontend Admin
```

Each unit is fully completed (design + code + tests) before moving to the next.
