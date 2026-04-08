# Domain Entities - Unit 1: Backend Foundation

## Entity Relationship Overview

```
Store
  |-- 1:N --> Admin
  |-- 1:N --> Table
  |               |-- 1:N --> TableSession
  |                               |-- 1:N --> Order
  |                                            |-- 1:N --> OrderItem
  |                                                         |-- N:1 --> MenuItem
  |-- 1:N --> Category
  |               |-- 1:N --> MenuItem
  |-- 1:N --> OrderHistory
```

---

## 1. Store

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | BIGINT | PK, AUTO_INCREMENT | Unique store identifier |
| name | VARCHAR(100) | NOT NULL | Store name |
| address | VARCHAR(255) | NULLABLE | Store address |
| phone | VARCHAR(20) | NULLABLE | Store phone number |
| business_hours | VARCHAR(100) | NULLABLE | Operating hours (e.g., "09:00-22:00") |
| created_at | DATETIME | NOT NULL, DEFAULT NOW | Record creation timestamp |
| updated_at | DATETIME | NOT NULL, DEFAULT NOW, ON UPDATE NOW | Last update timestamp |

**Indexes**: None additional (PK only)

---

## 2. Admin

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | BIGINT | PK, AUTO_INCREMENT | Unique admin identifier |
| store_id | BIGINT | FK(Store.id), NOT NULL | Owning store |
| username | VARCHAR(50) | NOT NULL | Admin username |
| password_hash | VARCHAR(255) | NOT NULL | bcrypt hashed password |
| created_at | DATETIME | NOT NULL, DEFAULT NOW | Record creation timestamp |
| updated_at | DATETIME | NOT NULL, DEFAULT NOW, ON UPDATE NOW | Last update timestamp |

**Indexes**:
- UNIQUE(store_id, username) - One username per store
- INDEX(store_id) - FK lookup

---

## 3. Table

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | BIGINT | PK, AUTO_INCREMENT | Unique table identifier |
| store_id | BIGINT | FK(Store.id), NOT NULL | Owning store |
| table_number | INT | NOT NULL | Table display number |
| password_hash | VARCHAR(255) | NOT NULL | bcrypt hashed table password |
| created_at | DATETIME | NOT NULL, DEFAULT NOW | Record creation timestamp |
| updated_at | DATETIME | NOT NULL, DEFAULT NOW, ON UPDATE NOW | Last update timestamp |

**Indexes**:
- UNIQUE(store_id, table_number) - One number per store
- INDEX(store_id) - FK lookup

---

## 4. TableSession

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | BIGINT | PK, AUTO_INCREMENT | Unique session identifier |
| table_id | BIGINT | FK(Table.id), NOT NULL | Associated table |
| store_id | BIGINT | FK(Store.id), NOT NULL | Owning store (denormalized for query efficiency) |
| started_at | DATETIME | NOT NULL, DEFAULT NOW | Session start time |
| completed_at | DATETIME | NULLABLE | Session end time (NULL = active) |

**Indexes**:
- INDEX(table_id, completed_at) - Find active session for table
- INDEX(store_id) - Store-scoped queries

**Business Rule**: Only one active session (completed_at IS NULL) per table at any time.

---

## 5. Category

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | BIGINT | PK, AUTO_INCREMENT | Unique category identifier |
| store_id | BIGINT | FK(Store.id), NOT NULL | Owning store |
| name | VARCHAR(50) | NOT NULL | Category name |
| display_order | INT | NOT NULL, DEFAULT 0 | Sort order (ascending) |
| created_at | DATETIME | NOT NULL, DEFAULT NOW | Record creation timestamp |
| updated_at | DATETIME | NOT NULL, DEFAULT NOW, ON UPDATE NOW | Last update timestamp |

**Indexes**:
- INDEX(store_id, display_order) - Ordered category listing
- UNIQUE(store_id, name) - No duplicate category names per store

---

## 6. MenuItem

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | BIGINT | PK, AUTO_INCREMENT | Unique item identifier |
| store_id | BIGINT | FK(Store.id), NOT NULL | Owning store (denormalized) |
| category_id | BIGINT | FK(Category.id), NOT NULL | Parent category |
| name | VARCHAR(100) | NOT NULL | Menu item name |
| price | INT | NOT NULL, CHECK >= 0 | Price in smallest currency unit (e.g., KRW) |
| description | TEXT | NULLABLE | Item description |
| image_url | VARCHAR(500) | NULLABLE | S3 image URL |
| display_order | INT | NOT NULL, DEFAULT 0 | Sort order within category |
| is_deleted | BOOLEAN | NOT NULL, DEFAULT FALSE | Soft-delete flag |
| created_at | DATETIME | NOT NULL, DEFAULT NOW | Record creation timestamp |
| updated_at | DATETIME | NOT NULL, DEFAULT NOW, ON UPDATE NOW | Last update timestamp |

**Indexes**:
- INDEX(store_id, category_id, is_deleted, display_order) - Menu listing query
- INDEX(store_id, is_deleted) - All active items for store

**Soft-Delete Rule**: Deleted items are hidden from menu listing but retained for order history references. Queries for customer-facing menu MUST filter `is_deleted = FALSE`.

---

## 7. Order

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | BIGINT | PK, AUTO_INCREMENT | Unique order identifier |
| store_id | BIGINT | FK(Store.id), NOT NULL | Owning store |
| table_id | BIGINT | FK(Table.id), NOT NULL | Ordering table |
| session_id | BIGINT | FK(TableSession.id), NOT NULL | Current table session |
| order_number | VARCHAR(20) | NOT NULL | Display order number (e.g., 20260408-001) |
| total_amount | INT | NOT NULL, CHECK >= 0 | Total order amount |
| status | ENUM('pending','preparing','completed') | NOT NULL, DEFAULT 'pending' | Order status |
| is_deleted | BOOLEAN | NOT NULL, DEFAULT FALSE | Soft-delete flag (admin deletion) |
| created_at | DATETIME | NOT NULL, DEFAULT NOW | Order time |
| updated_at | DATETIME | NOT NULL, DEFAULT NOW, ON UPDATE NOW | Last update timestamp |

**Indexes**:
- INDEX(store_id, is_deleted, created_at) - Store order listing
- INDEX(session_id, is_deleted) - Session order listing
- INDEX(table_id, is_deleted) - Table order listing
- UNIQUE(store_id, order_number) - Unique order number per store

**Order Number Generation**:
- Format: `YYYYMMDD-NNN` (e.g., 20260408-001)
- NNN: zero-padded sequential counter per store per day
- Generated by counting existing orders for store on current date + 1

---

## 8. OrderItem

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | BIGINT | PK, AUTO_INCREMENT | Unique item identifier |
| order_id | BIGINT | FK(Order.id), NOT NULL, ON DELETE CASCADE | Parent order |
| menu_item_id | BIGINT | FK(MenuItem.id), NOT NULL | Referenced menu item |
| name | VARCHAR(100) | NOT NULL | Menu item name (snapshot at order time) |
| quantity | INT | NOT NULL, CHECK >= 1 | Quantity ordered |
| unit_price | INT | NOT NULL, CHECK >= 0 | Price per unit (snapshot at order time) |

**Indexes**:
- INDEX(order_id) - Order items lookup

**Data Snapshot Rule**: `name` and `unit_price` are copied from MenuItem at order creation time. This preserves the price/name at the time of ordering, even if the MenuItem is later updated or soft-deleted.

---

## 9. OrderHistory

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | BIGINT | PK, AUTO_INCREMENT | Unique history record |
| store_id | BIGINT | FK(Store.id), NOT NULL | Owning store |
| table_id | BIGINT | FK(Table.id), NOT NULL | Table reference |
| session_id | BIGINT | NOT NULL | Original session ID (reference, not FK) |
| order_data | JSON | NOT NULL | Serialized order + items snapshot |
| session_started_at | DATETIME | NOT NULL | When session started |
| session_completed_at | DATETIME | NOT NULL | When session was completed |
| created_at | DATETIME | NOT NULL, DEFAULT NOW | Archive timestamp |

**Indexes**:
- INDEX(store_id, table_id, created_at) - History listing query
- INDEX(store_id, created_at) - Store-wide history with date filter
- INDEX(created_at) - Retention cleanup query

**order_data JSON Structure**:
```json
{
  "order_number": "20260408-001",
  "total_amount": 25000,
  "status": "completed",
  "items": [
    {"name": "Americano", "quantity": 2, "unit_price": 4500},
    {"name": "Cheesecake", "quantity": 1, "unit_price": 7000}
  ],
  "created_at": "2026-04-08T14:30:00Z"
}
```

**Retention Rule**: Records older than 30 days are eligible for deletion via scheduled cleanup.

---

## 10. LoginAttempt (Supporting Entity)

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | BIGINT | PK, AUTO_INCREMENT | Unique record |
| identifier | VARCHAR(100) | NOT NULL | Login target (e.g., "store:1:admin:john" or "store:1:table:5") |
| success | BOOLEAN | NOT NULL | Whether attempt succeeded |
| attempted_at | DATETIME | NOT NULL, DEFAULT NOW | Attempt timestamp |

**Indexes**:
- INDEX(identifier, attempted_at) - Rate limiting lookups

**Cleanup Rule**: Records older than 24 hours can be purged.
