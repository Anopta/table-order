# Functional Design Plan - Unit 1: Backend Foundation

## Overview
Design detailed business logic for database models (9 entities), authentication (admin + tablet), and cross-cutting infrastructure.

---

## Design Plan Checklist

### Phase 1: Domain Entities
- [x] Define all 9 entity models with field types, constraints, and defaults
- [x] Define entity relationships and foreign keys
- [x] Define indexes for query optimization
- [x] Define soft-delete vs hard-delete strategy

### Phase 2: Auth Business Logic
- [x] Define admin authentication flow with detailed rules
- [x] Define table tablet authentication flow with detailed rules
- [x] Define JWT token structure and lifecycle
- [x] Define rate limiting rules and lockout policy
- [x] Define password policy and hashing rules

### Phase 3: Business Rules
- [x] Define table session lifecycle rules
- [x] Define order status transition rules
- [x] Define multi-tenant data isolation rules
- [x] Define data retention and cleanup rules (30-day history)

### Phase 4: Validation Rules
- [x] Define input validation rules for all entities
- [x] Define price and quantity constraints
- [x] Define string length limits

---

## Questions

### Question 1
How should order numbers be generated per store?

A) Auto-incrementing integer per store per day, resetting daily (e.g., 1, 2, 3... resets next day)
B) Sequential across all days, never resetting (e.g., 1, 2, 3... always incrementing)
C) Formatted with date prefix (e.g., 20260408-001, 20260408-002)
X) Other (please describe after [Answer]: tag below)

[C]: 

### Question 2
Should deleted menu items be soft-deleted (hidden but retained) or hard-deleted?

A) Soft-delete (set is_deleted flag) - preserves data for order history references
B) Hard-delete - but copy menu item name/price into OrderItem at order creation time so history is preserved
X) Other (please describe after [Answer]: tag below)

[A]: 

### Question 3
When an admin deletes an order, what happens to the order status?

A) Order is hard-deleted from the database immediately
B) Order is soft-deleted (marked as cancelled/deleted but retained)
X) Other (please describe after [Answer]: tag below)

[B]: 

### Question 4
How should login rate limiting work?

A) Lock account for 15 minutes after 5 consecutive failed attempts
B) Progressive delay: 1s after 3rd fail, 5s after 5th, 30s after 8th, lock 15min after 10th
C) Simple limit: max 10 attempts per 5-minute window, then block for 5 minutes
X) Other (please describe after [Answer]: tag below)

[B]: 

### Question 5
For the Store entity, what fields are needed beyond the basics (id, name)?

A) Minimal: id, name, created_at, updated_at (keep it simple for MVP)
B) Standard: id, name, address, phone, business_hours, created_at, updated_at
C) Extended: id, name, address, phone, business_hours, description, logo_url, created_at, updated_at
X) Other (please describe after [Answer]: tag below)

[B]: 
