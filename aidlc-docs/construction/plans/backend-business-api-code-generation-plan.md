# Code Generation Plan - Unit 2: Backend Business API

## Unit Context
- **Unit**: Backend Business API
- **Requirements**: FR-02~05 (menu, cart, order, history), FR-07~09 (monitoring, table mgmt, menu mgmt)
- **Dependencies**: Unit 1 (models, auth, middleware, database)
- **Workspace Root**: /home/ec2-user/environment/aidlc-table-order
- **Code Location**: `backend/app/` (new modules: store, menu, table, order)

---

## Code Generation Steps

### Step 1: SSE EventBus
- [x] Create `backend/app/order/sse.py` - EventBus singleton, SSEEvent class, subscribe/unsubscribe/publish

### Step 2: Common Pagination
- [x] Create `backend/app/common/pagination.py` - PaginationParams, PaginatedResponse, cursor-based pagination helper

### Step 3: Store Module
- [x] Create `backend/app/store/__init__.py`
- [x] Create `backend/app/store/schemas.py` - StoreResponse
- [x] Create `backend/app/store/repository.py` - StoreRepository (get_by_id)
- [x] Create `backend/app/store/service.py` - StoreService
- [x] Create `backend/app/store/router.py` - GET /api/stores/{store_id}

### Step 4: Menu Module - Schemas & Repository
- [x] Create `backend/app/menu/__init__.py`
- [x] Create `backend/app/menu/schemas.py` - Category and MenuItem request/response schemas
- [x] Create `backend/app/menu/repository.py` - MenuRepository (category CRUD, item CRUD, reorder, count active items)

### Step 5: Menu Module - Service & Router
- [x] Create `backend/app/menu/service.py` - MenuService (category/item CRUD, soft-delete, reorder, S3 upload URL)
- [x] Create `backend/app/menu/router.py` - 10 endpoints (category CRUD + item CRUD + reorder + upload URL)

### Step 6: Table Module - Schemas & Repository
- [x] Create `backend/app/table/__init__.py`
- [x] Create `backend/app/table/schemas.py` - Table and session request/response schemas
- [x] Create `backend/app/table/repository.py` - TableRepository, TableSessionRepository, OrderHistoryRepository

### Step 7: Table Module - Service & Router
- [x] Create `backend/app/table/service.py` - TableService (CRUD, session complete with archival, history)
- [x] Create `backend/app/table/router.py` - 7 endpoints (CRUD + complete session + history)

### Step 8: Order Module - Schemas & Repository
- [x] Create `backend/app/order/__init__.py`
- [x] Create `backend/app/order/schemas.py` - Order request/response schemas with pagination
- [x] Create `backend/app/order/repository.py` - OrderRepository (create, list, get, status, soft-delete, count today)

### Step 9: Order Module - Service & Router
- [x] Create `backend/app/order/service.py` - OrderService (create with auto-session, status transition, SSE publish)
- [x] Create `backend/app/order/router.py` - 6 endpoints (create + list + get + status + delete + SSE stream)

### Step 10: Update Main App
- [x] Update `backend/app/main.py` - Include store, menu, table, order routers

### Step 11: Unit Tests - Store & Menu
- [x] Create `backend/tests/test_store/__init__.py`
- [x] Create `backend/tests/test_store/test_router.py` - Test store retrieval
- [x] Create `backend/tests/test_menu/__init__.py`
- [x] Create `backend/tests/test_menu/test_service.py` - Test category/item CRUD, soft-delete, reorder
- [x] Create `backend/tests/test_menu/test_router.py` - Test menu endpoints

### Step 12: Unit Tests - Table & Order
- [x] Create `backend/tests/test_table/__init__.py`
- [x] Create `backend/tests/test_table/test_service.py` - Test session complete, archival
- [x] Create `backend/tests/test_table/test_router.py` - Test table endpoints
- [x] Create `backend/tests/test_order/__init__.py`
- [x] Create `backend/tests/test_order/test_service.py` - Test order creation, status transitions, SSE
- [x] Create `backend/tests/test_order/test_router.py` - Test order endpoints

### Step 13: Code Summary
- [x] Create `aidlc-docs/construction/backend-business-api/code/code-summary.md`

---

## File Inventory (~40 files)

```
backend/app/
  common/pagination.py
  store/{__init__, schemas, repository, service, router}.py
  menu/{__init__, schemas, repository, service, router}.py
  table/{__init__, schemas, repository, service, router}.py
  order/{__init__, schemas, repository, service, router, sse}.py
  main.py (updated)

backend/tests/
  test_store/{__init__, test_router}.py
  test_menu/{__init__, test_service, test_router}.py
  test_table/{__init__, test_service, test_router}.py
  test_order/{__init__, test_service, test_router}.py
```
