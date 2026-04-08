# Unit of Work Plan

## Overview
Decompose the Table Order Service into manageable units of work for implementation. This is a monolithic application (single deployment) with logical modules.

---

## Decomposition Plan Checklist

### Phase 1: Unit Definition
- [x] Define unit boundaries and responsibilities
- [x] Map functional requirements to units
- [x] Document code organization strategy per unit

### Phase 2: Dependency Analysis
- [x] Map inter-unit dependencies
- [x] Determine implementation order
- [x] Identify shared components

### Phase 3: Artifact Generation
- [x] Generate unit-of-work.md with unit definitions
- [x] Generate unit-of-work-dependency.md with dependency matrix
- [x] Generate unit-of-work-story-map.md with requirement mappings
- [x] Validate unit boundaries and completeness

---

## Proposed Unit Decomposition

Based on the application design (layered architecture, single deployment), here is the proposed breakdown:

**Unit 1: Backend Foundation**
- Project setup (FastAPI, SQLAlchemy, Alembic)
- Database models for all 9 entities
- Common utilities (error handling, logging, middleware stack)
- Auth module (admin login, tablet login, JWT, bcrypt, rate limiting)

**Unit 2: Backend Business API**
- Store module (store data access)
- Menu module (category/item CRUD, S3 pre-signed URLs)
- Table module (CRUD, session lifecycle, history)
- Order module (creation, status, deletion, SSE streaming)

**Unit 3: Frontend Application**
- React project setup (TypeScript, Redux Toolkit, routing)
- Customer views (auto-login, menu browsing, cart, ordering, order history)
- Admin views (login, order dashboard with SSE, table management, menu management)
- Shared components (API client, SSE hook, UI primitives, route guards)

---

## Questions

### Question 1
Do you agree with the proposed 3-unit decomposition above?

A) Yes - 3 units as proposed (Backend Foundation → Backend Business API → Frontend Application)
B) No - I want a 2-unit split (Backend → Frontend)
C) No - I want a 4-unit split (Backend Foundation → Backend Business API → Frontend Customer → Frontend Admin)
X) Other (please describe after [Answer]: tag below)

[C]: 

### Question 2
What is the preferred project directory structure for this monolithic application?

A) Feature-based: separate directories per feature module (e.g., `backend/app/auth/`, `backend/app/orders/`, `frontend/src/features/menu/`)
B) Layer-based: separate directories per architectural layer (e.g., `backend/app/routers/`, `backend/app/services/`, `backend/app/repositories/`)
C) Hybrid: feature-based for backend, feature-based for frontend (e.g., `backend/app/auth/{router,service,repo}.py`, `frontend/src/features/menu/{components,slice}.ts`)
X) Other (please describe after [Answer]: tag below)

[A]: 
