# Application Design Plan

## Overview
Design the high-level component architecture for the Table Order Service, a multi-tenant system with Python FastAPI backend, React TypeScript frontend, MySQL database, and AWS deployment.

---

## Design Plan Checklist

### Phase 1: Component Identification
- [x] Identify backend API components (auth, menu, order, table, store management)
- [x] Identify frontend components (customer views, admin views, shared components)
- [x] Identify infrastructure components (database, S3, SSE)
- [x] Define component responsibilities and boundaries

### Phase 2: Component Methods
- [x] Define API endpoint signatures for each backend component
- [x] Define service layer method signatures
- [x] Define repository/data access layer method signatures
- [x] Define frontend component interfaces (props, state, API calls)

### Phase 3: Service Layer Design
- [x] Design authentication service (admin JWT, table tablet auto-login)
- [x] Design order service (creation, status management, history)
- [x] Design menu service (CRUD, S3 image integration)
- [x] Design table session service (lifecycle management)
- [x] Design SSE service (real-time order streaming)

### Phase 4: Component Dependencies
- [x] Map backend component dependencies
- [x] Map frontend-to-backend API dependencies
- [x] Map database entity relationships to components
- [x] Define communication patterns (REST, SSE)

### Phase 5: Consolidated Design
- [x] Create consolidated application-design.md
- [x] Validate design completeness and consistency

---

## Design Questions

Please answer the following questions by filling in the letter choice after each [Answer]: tag.

### Question 1
How should the backend API be organized?

A) Layered architecture (Router → Service → Repository → Database) with feature-based modules
B) Domain-driven design with bounded contexts per business domain
C) Simple flat structure with route handlers directly accessing database
X) Other (please describe after [Answer]: tag below)

[Answer]: A

### Question 2
How should the React frontend state management be handled?

A) React Context API + useReducer (lightweight, no external dependencies)
B) Redux Toolkit (robust state management, good for complex state)
C) Zustand (minimal boilerplate, modern approach)
X) Other (please describe after [Answer]: tag below)

[Answer]: B

### Question 3
How should the SSE (Server-Sent Events) connection be scoped for admin order monitoring?

A) One SSE connection per store - admin receives all table updates for their store
B) One SSE connection per table - admin opens separate connections per table
X) Other (please describe after [Answer]: tag below)

[Answer]: A

### Question 4
How should menu image upload to S3 be handled?

A) Direct upload from browser to S3 using pre-signed URLs (backend generates URL, frontend uploads directly)
B) Upload through backend API (frontend sends file to backend, backend uploads to S3)
X) Other (please describe after [Answer]: tag below)

[Answer]: A

### Question 5
How should the database migration strategy work?

A) Alembic (SQLAlchemy-based migration tool, standard for FastAPI projects)
B) Raw SQL migration scripts managed manually
X) Other (please describe after [Answer]: tag below)

[Answer]: A

### Question 6
How should the table tablet authentication differ from admin authentication?

A) Table tablets use a simplified token (store_id + table_id + password) stored in localStorage, admin uses full JWT with username/password
B) Both use JWT but with different token payloads and expiration policies
X) Other (please describe after [Answer]: tag below)

[Answer]: B
