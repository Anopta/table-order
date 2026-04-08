# Application Components

## Backend Components (Python FastAPI)

### 1. Auth Module
- **Purpose**: Handle authentication and authorization for both admin users and table tablets
- **Responsibilities**:
  - Admin login (store_id + username + password) → JWT token (16-hour expiry)
  - Table tablet login (store_id + table_id + password) → JWT token (16-hour expiry, different payload)
  - JWT token validation and refresh
  - Password hashing (bcrypt)
  - Login attempt rate limiting (brute-force prevention)
  - Role-based access control (admin vs tablet)

### 2. Store Module
- **Purpose**: Manage store information in a multi-tenant context
- **Responsibilities**:
  - Store data retrieval
  - Store-scoped data isolation (all queries filtered by store_id)
  - Store configuration management

### 3. Table Module
- **Purpose**: Manage tables and table session lifecycle
- **Responsibilities**:
  - Table CRUD (create, read, update, delete)
  - Table tablet initial setup (number, password)
  - Table session lifecycle management (start on first order, end on service complete)
  - Session close: move orders to history, reset table state
  - Past order history retrieval with date filtering

### 4. Menu Module
- **Purpose**: Manage menu categories and items
- **Responsibilities**:
  - Category CRUD
  - Menu item CRUD (name, price, description, category, image URL)
  - Menu display order management
  - S3 pre-signed URL generation for image upload
  - Input validation (required fields, price range)

### 5. Order Module
- **Purpose**: Handle order creation, status management, and real-time streaming
- **Responsibilities**:
  - Order creation from cart data (validate menu items, calculate totals)
  - Order status transitions (Pending → Preparing → Completed)
  - Order deletion (admin override) with total recalculation
  - Order listing with filtering (by table, by session)
  - SSE streaming for real-time order updates (per-store scope)

### 6. Common/Core Module
- **Purpose**: Shared infrastructure and cross-cutting concerns
- **Responsibilities**:
  - Database connection and session management (SQLAlchemy)
  - Base model definitions and common schemas
  - Error handling and exception classes
  - Structured logging configuration
  - CORS and security headers middleware
  - Request validation middleware
  - S3 client configuration

---

## Frontend Components (React + TypeScript + Redux Toolkit)

### 7. Customer Views
- **Purpose**: Customer-facing ordering interface
- **Responsibilities**:
  - Auto-login using stored JWT credentials
  - Menu browsing with category navigation
  - Cart management (add/remove items, quantity adjustment, localStorage persistence)
  - Order submission and confirmation flow
  - Order history display (current session only)

### 8. Admin Views
- **Purpose**: Store admin management interface
- **Responsibilities**:
  - Admin login form (store_id + username + password)
  - Real-time order monitoring dashboard (SSE-powered grid layout)
  - Order status management (Pending/Preparing/Completed)
  - Order deletion with confirmation
  - Table session management (setup, service complete)
  - Past order history viewer with date filtering
  - Menu management (CRUD with S3 image upload)

### 9. Shared Frontend Components
- **Purpose**: Reusable UI components and utilities
- **Responsibilities**:
  - Redux store configuration (slices: auth, menu, cart, orders)
  - API client (Axios/fetch wrapper with JWT interceptor)
  - SSE client hook for real-time updates
  - Common UI components (buttons, cards, modals, forms)
  - Route guards (auth-protected routes)
  - Error boundary and toast notifications

---

## Infrastructure Components

### 10. Database (MySQL via RDS)
- **Purpose**: Persistent data storage
- **Responsibilities**:
  - Store all application entities
  - Enforce referential integrity
  - Multi-tenant data isolation via store_id foreign keys
  - Alembic-managed schema migrations

### 11. Object Storage (AWS S3)
- **Purpose**: Menu image storage
- **Responsibilities**:
  - Store menu item images
  - Serve images via S3 URLs
  - Pre-signed URL generation for direct browser upload
  - Bucket policy: block public access, enforce encryption

### 12. Application Server (AWS EC2)
- **Purpose**: Host backend API and serve frontend static files
- **Responsibilities**:
  - Run FastAPI application (uvicorn)
  - Serve React build as static files (or via reverse proxy)
  - TLS termination (via load balancer or directly)
  - SSE connection management
