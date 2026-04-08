# Functional Design Plan - Unit 2: Backend Business API

## Overview
Design detailed business logic for the 4 business modules: Store, Menu, Table, and Order (including SSE). This unit builds on Unit 1's models, auth, and middleware.

## Design References
- Application design: `aidlc-docs/inception/application-design/component-methods.md`
- Application design: `aidlc-docs/inception/application-design/services.md`
- Domain entities: `aidlc-docs/construction/backend-foundation/functional-design/domain-entities.md`
- Business rules: `aidlc-docs/construction/backend-foundation/functional-design/business-rules.md`

---

## Plan Checklist

### Phase 1: Store Module Logic
- [x] Define store retrieval business logic

### Phase 2: Menu Module Logic
- [x] Define category CRUD logic with validation
- [x] Define menu item CRUD logic with soft-delete
- [x] Define display order management logic
- [x] Define S3 pre-signed URL generation flow

### Phase 3: Table Module Logic
- [x] Define table CRUD logic
- [x] Define table session lifecycle (auto-start, complete)
- [x] Define order archival logic (session complete transaction)
- [x] Define past order history retrieval logic

### Phase 4: Order Module Logic
- [x] Define order creation logic (validation, total calculation, session auto-start)
- [x] Define order number generation algorithm
- [x] Define order status transition logic
- [x] Define order deletion logic (soft-delete, total recalculation)
- [x] Define order listing logic (filters: table, session)

### Phase 5: SSE Module Logic
- [x] Define EventBus pub/sub pattern
- [x] Define SSE event types and payloads
- [x] Define connection lifecycle (subscribe, disconnect, cleanup)

---

## Questions

### Question 1
When a category is deleted, what should happen to menu items in that category?

A) Block deletion - prevent category delete if active (non-deleted) menu items exist
B) Cascade soft-delete - soft-delete all menu items in the category too
X) Other (please describe after [Answer]: tag below)

[Answer]: A

### Question 2
When listing orders for the admin dashboard, how should they be sorted?

A) Most recent first (newest orders on top)
B) Oldest first (first orders on top, like a queue)
X) Other (please describe after [Answer]: tag below)

[Answer]: A

### Question 3
When a table session is completed and orders are archived, should all orders be archived in one OrderHistory record per session, or one record per order?

A) One OrderHistory record per session - all orders combined into a single JSON blob
B) One OrderHistory record per order - each order gets its own history record
X) Other (please describe after [Answer]: tag below)

[Answer]: A
