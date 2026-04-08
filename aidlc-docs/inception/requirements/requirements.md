# Table Order Service - Requirements Document

## Intent Analysis

- **User Request**: Build a table order service (digital ordering system)
- **Request Type**: New Project (Greenfield)
- **Scope**: System-wide - Customer UI, Admin UI, Backend API, Database
- **Complexity**: Complex - Multiple user types, real-time features, session management, multi-tenant

---

## 1. Technical Stack Decisions

| Component | Technology | Notes |
|-----------|-----------|-------|
| Backend | Python + FastAPI | Async support, SSE-friendly |
| Frontend | React (TypeScript) | SPA, route-based customer/admin separation |
| Database | MySQL | Relational database |
| Deployment | AWS Cloud | EC2, RDS, S3, etc. |
| Image Storage | AWS S3 | Menu image upload/serving |
| Real-time | SSE (Server-Sent Events) | Order monitoring |
| Authentication | JWT Token | Admin 16-hour session |

## 2. Architecture Decisions

- **Multi-tenant**: Multiple stores supported (each store operates independently)
- **Scale**: Medium (1~5 stores, up to 50 tables concurrent)
- **UI Structure**: Single React app, customer/admin separated by URL routes
- **Data Retention**: Past order history retained for 30 days
- **Security**: Full security extension rules applied (SECURITY-01 ~ SECURITY-15)

---

## 3. Functional Requirements

### FR-01: Table Tablet Auto-Login and Session Management
- **Description**: Automatic authentication so customers can order immediately without a separate login process
- **Details**:
  - Admin performs one-time initial setup (store identifier, table number, table password)
  - Login credentials stored locally (localStorage)
  - Auto-login using stored credentials
- **Priority**: Must Have

### FR-02: Menu Browsing and Navigation
- **Description**: Customers browse store menus by category
- **Details**:
  - Menu screen is the default (home) screen
  - Category-based menu classification and display
  - Menu details: name, price, description, image
  - Quick navigation between categories
  - Card-style layout, touch-friendly (minimum 44x44px)
- **Priority**: Must Have

### FR-03: Cart Management
- **Description**: Temporarily store and modify selected menu items before ordering
- **Details**:
  - Add/remove menu items, adjust quantities
  - Real-time total price calculation
  - Clear cart
  - Client-side local storage (persists on page refresh)
  - Server transmission only on order confirmation
- **Priority**: Must Have

### FR-04: Order Creation
- **Description**: Convert cart items into an actual order
- **Details**:
  - Final order review
  - Order confirmation button
  - Success: Display order number, clear cart, auto-redirect to menu screen after 5 seconds
  - Failure: Display error message, retain cart
  - Order info: Store ID, Table ID, ordered items list (name, quantity, unit price), total amount, Session ID
- **Priority**: Must Have

### FR-05: Order History (Customer)
- **Description**: View order history for the current table
- **Details**:
  - Sorted by order time
  - Per order: order number, time, menu/quantity, amount, status (Pending/Preparing/Completed)
  - Display only current table session orders
  - Exclude orders from completed sessions
  - Pagination or infinite scroll
- **Priority**: Must Have

### FR-06: Store Admin Authentication
- **Description**: Admin login and session management
- **Details**:
  - Store identifier + username + password input
  - JWT token-based 16-hour session
  - Session persists on browser refresh
  - Auto-logout after 16 hours
  - bcrypt hashing, login attempt limiting
- **Priority**: Must Have

### FR-07: Real-time Order Monitoring
- **Description**: View and manage incoming orders in real-time
- **Details**:
  - SSE-based real-time updates (displayed within 2 seconds)
  - Grid/dashboard layout: per-table cards
  - Each table card: total order amount, latest order preview
  - Click order card for detailed view
  - Order status changes (Pending/Preparing/Completed)
  - New order visual highlight (color, animation)
  - Per-table filtering
- **Priority**: Must Have

### FR-08: Table Management
- **Description**: Per-table order status and session lifecycle management
- **Details**:
  - Table tablet initial setup (number, password, 16-hour session)
  - Order deletion (confirmation popup, immediate deletion, total amount recalculation)
  - Table session close (service complete): move order history to past records, reset order list/total to zero
  - Past order history view: reverse chronological, date filtering, Session ID grouping
- **Priority**: Must Have

### FR-09: Menu Management (Admin)
- **Description**: Dynamic menu information management
- **Details**:
  - Menu CRUD (list, create, update, delete)
  - Menu fields: name, price, description, category, image URL (S3)
  - Menu display order adjustment
  - Required field and price range validation
- **Priority**: Must Have

---

## 4. Non-Functional Requirements

### NFR-01: Performance
- Real-time order display via SSE (within 2 seconds)
- API response time: average under 500ms
- Medium-scale concurrent access handling (50 tables simultaneously)

### NFR-02: Security
- Full security extension rules applied (SECURITY-01 ~ SECURITY-15)
- JWT token-based authentication (admin)
- bcrypt password hashing
- Login attempt limiting (brute-force prevention)
- HTTPS enforced (TLS 1.2+)
- Input validation and SQL Injection prevention
- Restrictive CORS configuration
- HTTP security headers applied

### NFR-03: Reliability
- Order data integrity guaranteed
- Cart local storage prevents data loss
- Fail-closed principle on errors

### NFR-04: Usability
- Touch-friendly UI (minimum 44x44px touch targets)
- Intuitive card-based layout
- Clear visual hierarchy

### NFR-05: Maintainability
- Multi-tenant architecture for scalability
- RESTful API design
- Structured logging

### NFR-06: Data Management
- Past order history retained for 30 days
- Session-based order grouping
- Data encryption (at rest and in transit)

---

## 5. Constraints (Excluded Features)

### Features NOT implemented:
- Payment processing (PG integration, receipts, refunds, points/coupons)
- Complex authentication (OAuth, SNS login, 2FA/OTP)
- Image resizing/optimization, CMS, advertising
- Notification system (push, SMS, email, sound/vibration)
- Kitchen features (kitchen delivery, inventory management)
- Advanced features (data analytics, sales reports, staff management, reservations, reviews, multi-language)
- External integrations (delivery platforms, POS, social media, maps/translation APIs)

---

## 6. Data Model Overview

### Core Entities:
- **Store**: Store information (multi-tenant)
- **Admin**: Store admin account
- **Table**: Table information within a store
- **TableSession**: Table usage session (from first order to service completion)
- **Category**: Menu category
- **MenuItem**: Menu item
- **Order**: Order information
- **OrderItem**: Individual menu item within an order
- **OrderHistory**: Past order records (retained after service completion)

### Key Relationships:
- Store 1:N Admin
- Store 1:N Table
- Table 1:N TableSession
- TableSession 1:N Order
- Store 1:N Category
- Category 1:N MenuItem
- Order 1:N OrderItem
- OrderItem N:1 MenuItem
