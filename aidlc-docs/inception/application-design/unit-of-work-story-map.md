# Unit of Work - Requirements Mapping

## Requirements to Units Mapping

| Requirement | Description | Unit 1 | Unit 2 | Unit 3 | Unit 4 |
|-------------|-------------|--------|--------|--------|--------|
| FR-01 | Table Tablet Auto-Login | AUTH | | LOGIN UI | |
| FR-02 | Menu Browsing | | MENU API | MENU UI | |
| FR-03 | Cart Management | | | CART UI | |
| FR-04 | Order Creation | | ORDER API | ORDER UI | |
| FR-05 | Order History (Customer) | | ORDER API | HISTORY UI | |
| FR-06 | Store Admin Authentication | AUTH | | | LOGIN UI |
| FR-07 | Real-time Order Monitoring | | SSE + ORDER API | | DASHBOARD UI |
| FR-08 | Table Management | | TABLE API | | TABLE UI |
| FR-09 | Menu Management (Admin) | | MENU API + S3 | | MENU MGMT UI |

## Detailed Mapping

### Unit 1: Backend Foundation

| Requirement | What This Unit Provides |
|-------------|------------------------|
| FR-01 | Auth service: tablet JWT generation, credential validation |
| FR-06 | Auth service: admin JWT generation, bcrypt, rate limiting |
| NFR-02 | Security middleware stack, JWT validation, CORS, security headers |
| NFR-03 | Global error handler, fail-closed principle |
| NFR-05 | Structured logging, database connection management |
| NFR-06 | Database models with encryption-at-rest (RDS), Alembic migrations |

### Unit 2: Backend Business API

| Requirement | What This Unit Provides |
|-------------|------------------------|
| FR-02 | Menu API: list categories, list items by category |
| FR-04 | Order API: create order, validate items, calculate total |
| FR-05 | Order API: list orders by session, filter by table |
| FR-07 | Order API: SSE stream endpoint, EventBus, status updates |
| FR-08 | Table API: CRUD, session complete, order archival, past history |
| FR-09 | Menu API: item/category CRUD, reorder, S3 pre-signed URL |
| NFR-01 | SSE real-time delivery (<2s), optimized queries |
| NFR-06 | Order history archival, 30-day retention logic |

### Unit 3: Frontend Customer

| Requirement | What This Unit Provides |
|-------------|------------------------|
| FR-01 | Auto-login UI: stored credentials, auto-redirect |
| FR-02 | Menu page: category nav, card layout, touch-friendly (44x44px) |
| FR-03 | Cart page: add/remove, quantities, total, localStorage persistence |
| FR-04 | Order flow: review, confirm, success (5s redirect), error handling |
| FR-05 | Order history page: session orders, status display, pagination |
| NFR-04 | Touch-friendly UI, card layout, visual hierarchy |

### Unit 4: Frontend Admin

| Requirement | What This Unit Provides |
|-------------|------------------------|
| FR-06 | Admin login page: store_id + username + password form |
| FR-07 | Order dashboard: grid layout, table cards, SSE connection, status changes, new order highlights, filtering |
| FR-08 | Table management: setup form, session complete, order deletion, past history modal |
| FR-09 | Menu management: category list, item form, image uploader (S3) |

## NFR Coverage Across Units

| NFR | Unit 1 | Unit 2 | Unit 3 | Unit 4 |
|-----|--------|--------|--------|--------|
| NFR-01: Performance | DB connection pool | SSE <2s, optimized queries | Efficient rendering | SSE reconnect |
| NFR-02: Security | JWT, bcrypt, middleware, headers | Input validation, IDOR prevention | JWT storage | JWT storage, CORS |
| NFR-03: Reliability | Error handler, fail-closed | Transaction management | Cart localStorage | SSE auto-reconnect |
| NFR-04: Usability | | | Touch UI, 44px targets | Grid dashboard |
| NFR-05: Maintainability | Logging, layered arch | Feature modules | Redux slices | Feature modules |
| NFR-06: Data Management | Models, migrations | Archival, retention | | Date filtering |

## Completeness Verification

- **All 9 functional requirements** are covered across the 4 units
- **All 6 non-functional requirements** have implementation points in relevant units
- **No orphaned requirements** - every FR and NFR maps to at least one unit
- **No unit without purpose** - every unit maps to at least 2 functional requirements
