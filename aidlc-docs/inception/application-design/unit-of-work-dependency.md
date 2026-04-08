# Unit of Work - Dependency Matrix

## Dependency Overview

| Unit | Depends On | Provides To |
|------|-----------|-------------|
| Unit 1: Backend Foundation | None | Unit 2, Unit 3, Unit 4 |
| Unit 2: Backend Business API | Unit 1 | Unit 3, Unit 4 |
| Unit 3: Frontend Customer | Unit 1, Unit 2 | Unit 4 |
| Unit 4: Frontend Admin | Unit 1, Unit 2, Unit 3 | None |

## Dependency Matrix

```
                    Unit 1    Unit 2    Unit 3    Unit 4
                    Backend   Backend   Frontend  Frontend
                    Found.    Business  Customer  Admin
+-----------------+---------+---------+---------+---------+
| Unit 1: Found.  |    -    |         |         |         |
+-----------------+---------+---------+---------+---------+
| Unit 2: Business|  NEEDS  |    -    |         |         |
+-----------------+---------+---------+---------+---------+
| Unit 3: Customer|  NEEDS  |  NEEDS  |    -    |         |
+-----------------+---------+---------+---------+---------+
| Unit 4: Admin   |  NEEDS  |  NEEDS  |  NEEDS  |    -    |
+-----------------+---------+---------+---------+---------+
```

## Detailed Dependencies

### Unit 2 → Unit 1
- **Database models**: All 9 entity models defined in Unit 1
- **Auth middleware**: JWT validation and role extraction
- **Store isolation middleware**: Multi-tenant query filtering
- **Common utilities**: Error handling, logging, S3 client, exception classes
- **Database sessions**: SQLAlchemy async session factory
- **Pydantic base schemas**: Shared response/error schemas

### Unit 3 → Unit 1 + Unit 2
- **Auth API**: Login endpoints for table tablet authentication
- **Menu API**: Category and item listing endpoints
- **Order API**: Order creation and history listing endpoints
- **JWT token format**: Token structure for localStorage storage

### Unit 4 → Unit 1 + Unit 2 + Unit 3
- **Auth API**: Admin login endpoint
- **All management APIs**: Menu CRUD, table management, order management, SSE stream
- **Shared frontend infrastructure** (from Unit 3):
  - Redux store configuration
  - API client with JWT interceptor
  - Common UI components (Button, Card, Modal, Loading, ErrorMessage)
  - Auth slice and base routing setup

## Shared Components

### Shared by All Backend Units (Unit 1 → Unit 2)
- `app/database.py` - SQLAlchemy engine and session
- `app/models/*` - All database models
- `app/middleware/*` - Complete middleware stack
- `app/common/*` - Exceptions, logging, S3 client, dependencies
- `app/config.py` - Environment configuration

### Shared by All Frontend Units (Unit 3 → Unit 4)
- `src/app/store.ts` - Redux store
- `src/api/client.ts` - Axios with JWT interceptor
- `src/api/auth.ts` - Auth API calls
- `src/features/auth/authSlice.ts` - Auth state management
- `src/components/common/*` - Reusable UI components
- `src/layouts/*` - Layout shells

## Critical Path

```
Unit 1 ──> Unit 2 ──> Unit 3 ──> Unit 4
```

All units are strictly sequential. No parallelization possible due to cascading dependencies.

## Integration Points

| From | To | Integration Type | Contract |
|------|-----|-----------------|----------|
| Unit 3 → Unit 1 | Auth API | REST (POST) | JWT token exchange |
| Unit 3 → Unit 2 | Menu/Order API | REST (GET/POST) | JSON request/response |
| Unit 4 → Unit 1 | Auth API | REST (POST) | JWT token exchange |
| Unit 4 → Unit 2 | All Business APIs | REST (CRUD) | JSON request/response |
| Unit 4 → Unit 2 | Order SSE | SSE (GET stream) | text/event-stream |
| Unit 4 → Unit 2 | S3 Pre-signed URL | REST → S3 direct | Pre-signed URL flow |
