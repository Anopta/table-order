# Component Methods

## Backend API Endpoints (Router Layer)

### Auth Router (`/api/auth`)

| Method | Endpoint | Purpose | Auth Required |
|--------|----------|---------|---------------|
| POST | `/api/auth/admin/login` | Admin login → JWT token | No |
| POST | `/api/auth/table/login` | Table tablet login → JWT token | No |
| POST | `/api/auth/token/verify` | Verify JWT token validity | Yes |
| POST | `/api/auth/logout` | Invalidate session | Yes |

### Store Router (`/api/stores`)

| Method | Endpoint | Purpose | Auth Required |
|--------|----------|---------|---------------|
| GET | `/api/stores/{store_id}` | Get store details | Yes (Admin) |

### Table Router (`/api/stores/{store_id}/tables`)

| Method | Endpoint | Purpose | Auth Required |
|--------|----------|---------|---------------|
| GET | `/api/stores/{store_id}/tables` | List all tables for store | Yes (Admin) |
| POST | `/api/stores/{store_id}/tables` | Create/setup table | Yes (Admin) |
| GET | `/api/stores/{store_id}/tables/{table_id}` | Get table details | Yes (Admin/Tablet) |
| PUT | `/api/stores/{store_id}/tables/{table_id}` | Update table settings | Yes (Admin) |
| DELETE | `/api/stores/{store_id}/tables/{table_id}` | Delete table | Yes (Admin) |
| POST | `/api/stores/{store_id}/tables/{table_id}/complete-session` | End table session (service complete) | Yes (Admin) |
| GET | `/api/stores/{store_id}/tables/{table_id}/history` | Get past order history for table | Yes (Admin) |

### Menu Router (`/api/stores/{store_id}/menu`)

| Method | Endpoint | Purpose | Auth Required |
|--------|----------|---------|---------------|
| GET | `/api/stores/{store_id}/menu/categories` | List categories | Yes (Admin/Tablet) |
| POST | `/api/stores/{store_id}/menu/categories` | Create category | Yes (Admin) |
| PUT | `/api/stores/{store_id}/menu/categories/{category_id}` | Update category | Yes (Admin) |
| DELETE | `/api/stores/{store_id}/menu/categories/{category_id}` | Delete category | Yes (Admin) |
| GET | `/api/stores/{store_id}/menu/items` | List menu items (optionally by category) | Yes (Admin/Tablet) |
| POST | `/api/stores/{store_id}/menu/items` | Create menu item | Yes (Admin) |
| PUT | `/api/stores/{store_id}/menu/items/{item_id}` | Update menu item | Yes (Admin) |
| DELETE | `/api/stores/{store_id}/menu/items/{item_id}` | Delete menu item | Yes (Admin) |
| PUT | `/api/stores/{store_id}/menu/items/reorder` | Reorder menu items | Yes (Admin) |
| POST | `/api/stores/{store_id}/menu/upload-url` | Generate S3 pre-signed URL | Yes (Admin) |

### Order Router (`/api/stores/{store_id}/orders`)

| Method | Endpoint | Purpose | Auth Required |
|--------|----------|---------|---------------|
| POST | `/api/stores/{store_id}/orders` | Create new order | Yes (Tablet) |
| GET | `/api/stores/{store_id}/orders` | List orders (filterable by table, session) | Yes (Admin/Tablet) |
| GET | `/api/stores/{store_id}/orders/{order_id}` | Get order details | Yes (Admin/Tablet) |
| PUT | `/api/stores/{store_id}/orders/{order_id}/status` | Update order status | Yes (Admin) |
| DELETE | `/api/stores/{store_id}/orders/{order_id}` | Delete order (admin override) | Yes (Admin) |
| GET | `/api/stores/{store_id}/orders/stream` | SSE stream for real-time order updates | Yes (Admin) |

---

## Backend Service Layer Methods

### AuthService
- `authenticate_admin(store_id, username, password) → JWTToken` - Validate admin credentials, return JWT
- `authenticate_table(store_id, table_id, password) → JWTToken` - Validate table credentials, return JWT
- `verify_token(token) → TokenPayload` - Decode and validate JWT token
- `hash_password(password) → str` - Hash password with bcrypt
- `check_rate_limit(identifier) → bool` - Check login attempt rate limit

### StoreService
- `get_store(store_id) → Store` - Retrieve store details

### TableService
- `list_tables(store_id) → List[Table]` - List all tables for a store
- `create_table(store_id, table_data) → Table` - Create new table with password
- `get_table(store_id, table_id) → Table` - Get table details
- `update_table(store_id, table_id, table_data) → Table` - Update table settings
- `delete_table(store_id, table_id) → None` - Delete table
- `complete_session(store_id, table_id) → None` - End session, archive orders, reset state
- `get_table_history(store_id, table_id, date_from, date_to) → List[OrderHistory]` - Get past orders

### MenuService
- `list_categories(store_id) → List[Category]` - List all categories
- `create_category(store_id, category_data) → Category` - Create category
- `update_category(store_id, category_id, data) → Category` - Update category
- `delete_category(store_id, category_id) → None` - Delete category
- `list_items(store_id, category_id?) → List[MenuItem]` - List menu items
- `create_item(store_id, item_data) → MenuItem` - Create menu item
- `update_item(store_id, item_id, data) → MenuItem` - Update menu item
- `delete_item(store_id, item_id) → None` - Delete menu item
- `reorder_items(store_id, item_order_list) → None` - Update display order
- `generate_upload_url(store_id, filename) → PreSignedURL` - Generate S3 pre-signed URL

### OrderService
- `create_order(store_id, table_id, session_id, items) → Order` - Create order, validate items, calculate total
- `list_orders(store_id, table_id?, session_id?) → List[Order]` - List orders with filters
- `get_order(store_id, order_id) → Order` - Get order details
- `update_order_status(store_id, order_id, status) → Order` - Transition order status
- `delete_order(store_id, order_id) → None` - Delete order, recalculate table total
- `stream_orders(store_id) → AsyncGenerator[OrderEvent]` - SSE stream for store orders

---

## Backend Repository Layer Methods

### AuthRepository
- `get_admin_by_username(store_id, username) → Admin` - Fetch admin record
- `get_login_attempts(identifier) → int` - Count recent login attempts
- `record_login_attempt(identifier, success) → None` - Log attempt

### StoreRepository
- `get_by_id(store_id) → Store` - Fetch store by ID

### TableRepository
- `list_by_store(store_id) → List[Table]` - All tables for store
- `get_by_id(store_id, table_id) → Table` - Single table
- `create(store_id, data) → Table` - Insert table
- `update(store_id, table_id, data) → Table` - Update table
- `delete(store_id, table_id) → None` - Delete table

### TableSessionRepository
- `get_active_session(store_id, table_id) → TableSession` - Current active session
- `create_session(store_id, table_id) → TableSession` - Start new session
- `close_session(session_id) → None` - End session with timestamp

### MenuRepository
- `list_categories(store_id) → List[Category]` - All categories
- `create_category(store_id, data) → Category` - Insert category
- `update_category(category_id, data) → Category` - Update category
- `delete_category(category_id) → None` - Delete category
- `list_items(store_id, category_id?) → List[MenuItem]` - Menu items
- `create_item(store_id, data) → MenuItem` - Insert item
- `update_item(item_id, data) → MenuItem` - Update item
- `delete_item(item_id) → None` - Delete item
- `update_item_order(item_order_list) → None` - Batch update display order

### OrderRepository
- `create(store_id, order_data) → Order` - Insert order with items
- `list_by_filters(store_id, table_id?, session_id?) → List[Order]` - Query orders
- `get_by_id(store_id, order_id) → Order` - Single order
- `update_status(order_id, status) → Order` - Update status
- `delete(order_id) → None` - Delete order
- `archive_session_orders(session_id) → None` - Move orders to history table
- `get_history(store_id, table_id, date_from?, date_to?) → List[OrderHistory]` - Past orders

---

## Frontend Redux Slices

### authSlice
- `loginAdmin(credentials) → AsyncThunk` - Admin login
- `loginTable(credentials) → AsyncThunk` - Table tablet login
- `logout() → Action` - Clear auth state
- `verifyToken() → AsyncThunk` - Verify stored token

### menuSlice
- `fetchCategories(store_id) → AsyncThunk` - Load categories
- `fetchMenuItems(store_id) → AsyncThunk` - Load menu items
- `createMenuItem(data) → AsyncThunk` - Create item (admin)
- `updateMenuItem(data) → AsyncThunk` - Update item (admin)
- `deleteMenuItem(item_id) → AsyncThunk` - Delete item (admin)

### cartSlice
- `addItem(menuItem) → Action` - Add item to cart
- `removeItem(itemId) → Action` - Remove item from cart
- `updateQuantity(itemId, quantity) → Action` - Change quantity
- `clearCart() → Action` - Empty cart
- State persisted to localStorage via middleware

### orderSlice
- `createOrder(orderData) → AsyncThunk` - Submit order
- `fetchOrders(filters) → AsyncThunk` - Load orders
- `updateOrderStatus(orderId, status) → AsyncThunk` - Change status (admin)
- `deleteOrder(orderId) → AsyncThunk` - Delete order (admin)
- `connectSSE(storeId) → Middleware` - Start SSE connection
- `disconnectSSE() → Middleware` - Close SSE connection

### tableSlice (admin only)
- `fetchTables(storeId) → AsyncThunk` - Load tables
- `createTable(data) → AsyncThunk` - Setup table
- `completeSession(tableId) → AsyncThunk` - End table session
- `fetchTableHistory(tableId, filters) → AsyncThunk` - Past orders
