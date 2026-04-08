# Code Generation Plan - Unit 1: Backend Foundation

## Unit Context
- **Unit**: Backend Foundation
- **Requirements**: FR-01 (tablet auto-login), FR-06 (admin auth), NFR-01~06
- **Dependencies**: None (this is the foundation unit)
- **Provides To**: Unit 2 (models, auth, middleware), Unit 3 & 4 (auth API)
- **Workspace Root**: /home/ec2-user/environment/aidlc-table-order
- **Code Location**: `backend/` directory at workspace root

## Design References
- Domain entities: `aidlc-docs/construction/backend-foundation/functional-design/domain-entities.md`
- Business logic: `aidlc-docs/construction/backend-foundation/functional-design/business-logic-model.md`
- Business rules: `aidlc-docs/construction/backend-foundation/functional-design/business-rules.md`
- NFR patterns: `aidlc-docs/construction/backend-foundation/nfr-design/nfr-design-patterns.md`
- Logical components: `aidlc-docs/construction/backend-foundation/nfr-design/logical-components.md`
- Tech stack: `aidlc-docs/construction/backend-foundation/nfr-requirements/tech-stack-decisions.md`

---

## Code Generation Steps

### Step 1: Project Structure and Dependencies
- [x] Create `backend/` directory structure (feature-based modules)
- [x] Create `backend/requirements.txt` with pinned packages
- [x] Create `backend/requirements-dev.txt` with dev/test packages
- [x] Create `backend/.env.example` with all environment variables (no real values)
- [x] Create `backend/app/__init__.py`

### Step 2: Configuration Module
- [x] Create `backend/app/config.py` - Pydantic Settings for environment config
- [x] Create `backend/app/database.py` - SQLAlchemy async engine, session factory, get_db_session dependency

### Step 3: Common Utilities
- [x] Create `backend/app/common/__init__.py`
- [x] Create `backend/app/common/exceptions.py` - Exception hierarchy (AppException, ValidationError, AuthenticationError, etc.)
- [x] Create `backend/app/common/logging.py` - Structured logging setup with structlog
- [x] Create `backend/app/common/s3.py` - Async S3 client wrapper (pre-signed URL generation, head_bucket)
- [x] Create `backend/app/common/secrets.py` - SecretsCache with TTL-based refresh
- [x] Create `backend/app/common/dependencies.py` - Shared FastAPI dependencies (get_current_user, require_role, verify_store_access)

### Step 4: Database Models
- [x] Create `backend/app/models/__init__.py` - Export all models
- [x] Create `backend/app/models/base.py` - Base model, TimestampMixin
- [x] Create `backend/app/models/store.py` - Store entity
- [x] Create `backend/app/models/admin.py` - Admin entity
- [x] Create `backend/app/models/table.py` - Table entity
- [x] Create `backend/app/models/table_session.py` - TableSession entity
- [x] Create `backend/app/models/category.py` - Category entity
- [x] Create `backend/app/models/menu_item.py` - MenuItem entity (with soft-delete)
- [x] Create `backend/app/models/order.py` - Order entity (with soft-delete)
- [x] Create `backend/app/models/order_item.py` - OrderItem entity (with data snapshot)
- [x] Create `backend/app/models/order_history.py` - OrderHistory entity (JSON data)
- [x] Create `backend/app/models/login_attempt.py` - LoginAttempt entity

### Step 5: Alembic Migration Setup
- [x] Create `backend/alembic.ini` - Alembic configuration
- [x] Create `backend/alembic/env.py` - Async migration environment
- [x] Create `backend/alembic/script.py.mako` - Migration template
- [x] Create `backend/alembic/versions/001_initial_schema.py` - Initial migration for all 10 entities

### Step 6: Middleware Layer
- [x] Create `backend/app/middleware/__init__.py`
- [x] Create `backend/app/middleware/error_handler.py` - Global error handler (exception-to-HTTP mapping)
- [x] Create `backend/app/middleware/request_id.py` - Request ID generation (UUID v4)
- [x] Create `backend/app/middleware/request_logging.py` - Structured request/response logging
- [x] Create `backend/app/middleware/security_headers.py` - CSP, HSTS, X-Content-Type-Options, X-Frame-Options, Referrer-Policy

### Step 7: Auth Module - Schemas
- [x] Create `backend/app/auth/__init__.py`
- [x] Create `backend/app/auth/schemas.py` - Pydantic models: AdminLoginRequest, TableLoginRequest, TokenResponse, TokenPayload (with OpenAPI examples)

### Step 8: Auth Module - Repository
- [x] Create `backend/app/auth/repository.py` - AuthRepository: get_admin_by_username, get_table_by_number, get_recent_failed_attempts, record_login_attempt

### Step 9: Auth Module - Service
- [x] Create `backend/app/auth/service.py` - AuthService: authenticate_admin, authenticate_table, verify_token, hash_password
- [x] Create `backend/app/auth/rate_limiter.py` - RateLimiter: progressive delay check algorithm

### Step 10: Auth Module - Router
- [x] Create `backend/app/auth/router.py` - Auth endpoints: POST /admin/login, POST /table/login, POST /token/verify, POST /logout

### Step 11: Health Check
- [x] Create `backend/app/health/__init__.py`
- [x] Create `backend/app/health/router.py` - GET /health with DB and S3 component probes

### Step 12: Main Application Assembly
- [x] Create `backend/app/main.py` - FastAPI app creation, middleware registration, router inclusion, startup/shutdown hooks

### Step 13: Unit Tests - Models
- [x] Create `backend/tests/__init__.py`
- [x] Create `backend/tests/conftest.py` - Test fixtures (async DB session, test client, auth tokens)
- [x] Create `backend/tests/test_models/__init__.py`
- [x] Create `backend/tests/test_models/test_entities.py` - Test model creation, relationships, constraints

### Step 14: Unit Tests - Auth
- [x] Create `backend/tests/test_auth/__init__.py`
- [x] Create `backend/tests/test_auth/test_service.py` - Test authenticate_admin, authenticate_table, password hashing
- [x] Create `backend/tests/test_auth/test_rate_limiter.py` - Test progressive delay algorithm
- [x] Create `backend/tests/test_auth/test_router.py` - Test login endpoints, token verify, error cases

### Step 15: Unit Tests - Middleware and Common
- [x] Create `backend/tests/test_middleware/__init__.py`
- [x] Create `backend/tests/test_middleware/test_error_handler.py` - Test exception-to-HTTP mapping
- [x] Create `backend/tests/test_common/__init__.py`
- [x] Create `backend/tests/test_common/test_dependencies.py` - Test auth dependencies, store isolation

### Step 16: Code Summary Documentation
- [x] Create `aidlc-docs/construction/backend-foundation/code/code-summary.md` - Summary of all generated files with descriptions

---

## File Inventory (Expected Output)

### Application Code (backend/)
```
backend/
  requirements.txt
  requirements-dev.txt
  .env.example
  alembic.ini
  alembic/
    env.py
    script.py.mako
    versions/
      001_initial_schema.py
  app/
    __init__.py
    main.py
    config.py
    database.py
    common/
      __init__.py
      exceptions.py
      logging.py
      s3.py
      secrets.py
      dependencies.py
    models/
      __init__.py
      base.py
      store.py
      admin.py
      table.py
      table_session.py
      category.py
      menu_item.py
      order.py
      order_item.py
      order_history.py
      login_attempt.py
    middleware/
      __init__.py
      error_handler.py
      request_id.py
      request_logging.py
      security_headers.py
    auth/
      __init__.py
      schemas.py
      repository.py
      service.py
      rate_limiter.py
      router.py
    health/
      __init__.py
      router.py
  tests/
    __init__.py
    conftest.py
    test_models/
      __init__.py
      test_entities.py
    test_auth/
      __init__.py
      test_service.py
      test_rate_limiter.py
      test_router.py
    test_middleware/
      __init__.py
      test_error_handler.py
    test_common/
      __init__.py
      test_dependencies.py
```

**Total**: ~45 files
