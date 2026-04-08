# NFR Requirements - Unit 2: Backend Business API

## Inherited from Unit 1
All foundation NFRs apply: security middleware, JWT auth, CORS, security headers, structured logging, error handling, connection pooling, encryption. See `aidlc-docs/construction/backend-foundation/nfr-requirements/`.

## Unit 2 Specific Requirements

### P-U2-01: SSE Performance
- Events delivered to admin dashboard within 2 seconds of order creation
- SSE connections: up to 5 concurrent per store (1 per admin)
- No explicit connection limit enforced (medium scale adequate)
- Backpressure: unlimited queue per client (rely on disconnect cleanup)
- Connection timeout: none (long-lived, EventSource auto-reconnects)

### P-U2-02: Order Creation Latency
- Target: < 500ms including session auto-start, item validation, total calculation
- Single DB transaction for order + items insert

### P-U2-03: Session Complete Latency
- Target: < 1000ms for archival transaction (serialize + insert history + delete orders + close session)
- Single DB transaction, rollback on any failure

### P-U2-04: Pagination
- Strategy: Cursor-based (last_id + limit)
- Default page size: 20
- Maximum page size: 100
- Applied to: order listings, history listings

### S-U2-01: Input Validation (SECURITY-05)
- All 24 business endpoints validate inputs via Pydantic schemas
- Parameterized queries via SQLAlchemy (SQL injection prevention)
- Menu item price: integer >= 0
- Order item quantity: integer >= 1
- String lengths enforced per entity definitions

### S-U2-02: Authorization (SECURITY-08)
- All endpoints enforce role-based access via require_role dependency
- Tablet: menu browsing (read), order creation, own session order listing
- Admin: full CRUD on menu/tables/orders, SSE stream, history
- Store isolation: every query scoped by store_id from JWT

### S-U2-03: Transaction Integrity
- Session complete: atomic transaction (archive + delete + close)
- Order creation: atomic (order + items in single transaction)
- Database session auto-rollback on exception (inherited from Unit 1)

## Security Rule Compliance (Unit 2)

| Rule | Status | Implementation |
|------|--------|---------------|
| SECURITY-05 | Compliant | Pydantic validation on all 24 endpoints, parameterized queries |
| SECURITY-08 | Compliant | Role-based access on all endpoints, store isolation |
| SECURITY-11 | Compliant | Rate limiting inherited, business logic abuse: order validation prevents invalid items |
| SECURITY-15 | Compliant | All DB/S3 calls in try/except, transaction rollback, global error handler |
| Others | Inherited | From Unit 1 middleware and infrastructure |
