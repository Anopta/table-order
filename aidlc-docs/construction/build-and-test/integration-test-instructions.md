# Integration Test Instructions

## Purpose
Test end-to-end interactions between backend and frontend, validating the complete order flow across all modules.

## Setup Integration Test Environment

### 1. Start MySQL
```bash
# Ensure MySQL is running and database exists
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS table_order_test CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
```

### 2. Start Backend
```bash
cd backend
source venv/bin/activate
# Use test database
DB_NAME=table_order_test alembic upgrade head
DB_NAME=table_order_test uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 3. Start Frontend
```bash
cd frontend
npm run dev
```

## Integration Test Scenarios

### Scenario 1: Complete Customer Order Flow
1. **Setup**: Admin creates store, table, and menu items via API
2. **Table Login**: POST /api/auth/table/login with table credentials
3. **Browse Menu**: GET /api/stores/{id}/menu/categories + GET /api/stores/{id}/menu/items
4. **Create Order**: POST /api/stores/{id}/orders with menu items
5. **Verify**: Order appears with correct total, order number format (YYYYMMDD-NNN)
6. **View History**: GET /api/stores/{id}/orders shows the order

**Expected Results**:
- JWT token returned on login
- Menu items returned with categories
- Order created with auto-session
- Order number follows format
- Order visible in history with status "pending"

### Scenario 2: Admin Order Management Flow
1. **Admin Login**: POST /api/auth/admin/login
2. **View Dashboard**: GET /api/stores/{id}/tables (tables with session info)
3. **SSE Stream**: GET /api/stores/{id}/orders/stream (connect SSE)
4. **Customer Places Order**: (from another client)
5. **Verify SSE**: Receive "order_created" event
6. **Update Status**: PUT /api/stores/{id}/orders/{orderId}/status → preparing → completed
7. **Verify SSE**: Receive "order_updated" events

**Expected Results**:
- SSE events delivered within 2 seconds
- Status transitions work correctly
- Dashboard reflects real-time changes

### Scenario 3: Table Session Lifecycle
1. **Customer orders** (creates auto-session)
2. **Customer orders again** (same session)
3. **Admin completes session**: POST /api/stores/{id}/tables/{tableId}/complete-session
4. **Verify**: Orders archived to history, table total reset to 0
5. **New customer orders**: New session auto-created
6. **Verify**: Previous orders not visible to new customer

**Expected Results**:
- Session auto-starts on first order
- Session complete archives all orders to OrderHistory (one JSON record)
- Active orders deleted after archive
- New session isolated from previous

### Scenario 4: Menu Management Flow
1. **Create Category**: POST /api/stores/{id}/menu/categories
2. **Create Menu Item**: POST /api/stores/{id}/menu/items
3. **Upload Image**: POST /api/stores/{id}/menu/upload-url → PUT to S3
4. **Update Item**: PUT /api/stores/{id}/menu/items/{id} with image_url
5. **Delete Item**: DELETE /api/stores/{id}/menu/items/{id} (soft-delete)
6. **Verify**: Item hidden from menu, still referenced in order history

**Expected Results**:
- Category CRUD works
- Menu item CRUD with soft-delete works
- S3 pre-signed URL generated (upload requires real S3 bucket)
- Deleted item excluded from customer menu

### Scenario 5: Security & Multi-Tenant Isolation
1. **Create Store A and Store B** with admins
2. **Store A admin** tries to access Store B data
3. **Verify**: 403 Forbidden returned
4. **Table tablet** tries to access admin-only endpoints
5. **Verify**: 403 Forbidden returned
6. **Expired token** used for request
7. **Verify**: 401 Unauthorized returned

**Expected Results**:
- Store isolation enforced (no cross-store access)
- Role-based access enforced (tablet vs admin)
- Token expiration enforced

## Manual Integration Test Checklist

- [ ] Customer: Table login with stored credentials
- [ ] Customer: Browse menu by category
- [ ] Customer: Add items to cart, adjust quantities
- [ ] Customer: Place order, see success page with 5s redirect
- [ ] Customer: View order history with status
- [ ] Admin: Login with credentials
- [ ] Admin: See real-time orders on dashboard (SSE)
- [ ] Admin: Change order status (pending → preparing → completed)
- [ ] Admin: Delete order with confirmation
- [ ] Admin: Complete table session, verify history archived
- [ ] Admin: View past order history with date filter
- [ ] Admin: Create/edit/delete menu items
- [ ] Admin: Upload menu image via S3
- [ ] Security: Cross-store access blocked
- [ ] Security: Tablet cannot access admin endpoints
- [ ] Security: Expired tokens rejected
