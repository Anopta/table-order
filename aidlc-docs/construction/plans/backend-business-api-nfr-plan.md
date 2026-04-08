# NFR Requirements & Design Plan - Unit 2: Backend Business API

## Overview
Most NFR decisions are inherited from Unit 1 (tech stack, security, middleware, logging, connection pool). This plan focuses on NFR concerns specific to Unit 2: SSE connections, transaction management, and business API performance.

---

## Plan Checklist

### Phase 1: NFR Requirements (Unit 2 specific)
- [x] Define SSE connection limits and timeout behavior
- [x] Define transaction isolation for session complete
- [x] Define order listing pagination strategy
- [x] Map SECURITY rules to Unit 2 endpoints

### Phase 2: NFR Design Patterns (Unit 2 specific)
- [x] Design SSE EventBus implementation pattern
- [x] Design transactional session complete pattern
- [x] Design pagination pattern for order/history listing

---

## Questions

### Question 1
What pagination strategy should be used for order listings and history?

A) Offset-based pagination (page number + page size, simpler to implement)
B) Cursor-based pagination (last_id + limit, better for real-time data with inserts)
X) Other (please describe after [Answer]: tag below)

[Answer]: B

### Question 2
What should happen if an SSE client is slow to consume events (backpressure)?

A) Drop events if queue exceeds 100 items (prevent memory buildup, client will re-fetch on reconnect)
B) Unlimited queue (rely on client disconnect timeout to clean up)
X) Other (please describe after [Answer]: tag below)

[Answer]: B
