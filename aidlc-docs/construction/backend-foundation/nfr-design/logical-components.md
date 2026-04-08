# Logical Components - Unit 1: Backend Foundation

## Component Overview

```
+------------------------------------------------------------------+
|                         FastAPI Application                       |
|                                                                   |
|  +-----------------------------------------------------------+   |
|  |                   Middleware Layer                          |   |
|  |  GlobalErrorHandler > RequestID > Logging > Headers > CORS |   |
|  +-----------------------------------------------------------+   |
|                              |                                    |
|  +-----------------------------------------------------------+   |
|  |                   Dependency Layer                          |   |
|  |  get_db_session | get_current_user | verify_store_access   |   |
|  |  require_role   | rate_limit_check | get_*_service         |   |
|  +-----------------------------------------------------------+   |
|                              |                                    |
|  +-----------------------------------------------------------+   |
|  |                   Router Layer                              |   |
|  |  AuthRouter (public + protected)                           |   |
|  |  HealthRouter (public)                                     |   |
|  +-----------------------------------------------------------+   |
|                              |                                    |
|  +-----------------------------------------------------------+   |
|  |                   Service Layer                             |   |
|  |  AuthService                                               |   |
|  +-----------------------------------------------------------+   |
|                              |                                    |
|  +-----------------------------------------------------------+   |
|  |                   Repository Layer                          |   |
|  |  AuthRepository                                            |   |
|  +-----------------------------------------------------------+   |
|                              |                                    |
+------------------------------------------------------------------+
         |                    |                    |
         v                    v                    v
+----------------+  +------------------+  +------------------+
|   MySQL (RDS)  |  |  Secrets Cache   |  |   S3 Client      |
|   Async Engine |  |  (TTL 1h)        |  |   (aioboto3)     |
|   Pool 10-50   |  |  DB creds + JWT  |  |   Pre-signed URLs|
+----------------+  +------------------+  +------------------+
         |                    |
         v                    v
+----------------+  +------------------+
|  MySQL RDS     |  |  AWS Secrets     |
|  Instance      |  |  Manager         |
+----------------+  +------------------+
```

---

## Component Definitions

### 1. FastAPI Application (`main.py`)

**Purpose**: Application entry point and assembly

**Responsibilities**:
- Create FastAPI instance with OpenAPI metadata
- Register all middleware in correct order
- Include all routers with prefixes
- Run startup/shutdown lifecycle hooks

**Lifecycle Hooks**:
- **on_startup**: Initialize DB engine, preload secrets cache, initialize S3 client
- **on_shutdown**: Close DB engine, drain connections, cleanup

---

### 2. Middleware Components

#### 2a. GlobalErrorHandlerMiddleware
- **Input**: Any unhandled exception
- **Output**: Standardized JSON error response
- **Pattern**: Exception-to-HTTP mapping (see nfr-design-patterns.md)

#### 2b. RequestIDMiddleware
- **Input**: Incoming request
- **Output**: UUID v4 attached to `request.state.request_id` and `X-Request-ID` response header
- **Scope**: Every request

#### 2c. RequestLoggingMiddleware
- **Input**: Request + response
- **Output**: Structured log entry with method, path, status, duration
- **Binds**: request_id to structlog context vars

#### 2d. SecurityHeadersMiddleware
- **Input**: Any response
- **Output**: Response with 5 security headers added
- **Headers**: CSP, HSTS, X-Content-Type-Options, X-Frame-Options, Referrer-Policy

#### 2e. CORSMiddleware (FastAPI built-in)
- **Config**: Allowed origins from `CORS_ORIGINS` env var
- **Methods**: GET, POST, PUT, DELETE
- **Headers**: Content-Type, Authorization

---

### 3. Dependency Components

#### 3a. Database Session Provider (`get_db_session`)
- **Returns**: `AsyncSession` from connection pool
- **Pattern**: Context manager with auto-commit/rollback

#### 3b. Auth Dependencies
- `get_current_user`: JWT validation → `TokenPayload`
- `require_role(roles)`: Factory returning role-checking dependency
- `verify_store_access`: URL store_id vs JWT store_id validation

#### 3c. Rate Limiter (`RateLimiter`)
- **Pattern**: Progressive delay (see nfr-design-patterns.md)
- **Storage**: LoginAttempt table via AuthRepository
- **Applied to**: Login endpoints only

#### 3d. Service/Repository Factories
- `get_auth_repository(session)` → `AuthRepository`
- `get_auth_service(repo)` → `AuthService`
- Composable via Depends() chain

---

### 4. Service Components

#### 4a. AuthService
- **Dependencies**: AuthRepository, RateLimiter, password hasher, JWT encoder
- **Methods**: authenticate_admin, authenticate_table, verify_token, hash_password
- **Business Logic**: Credential validation, token generation, attempt recording

---

### 5. Repository Components

#### 5a. AuthRepository
- **Dependencies**: AsyncSession
- **Methods**: get_admin_by_username, get_login_attempts, record_login_attempt
- **Data Access**: Store, Admin, Table, LoginAttempt tables

---

### 6. Infrastructure Components

#### 6a. Database Engine
- **Type**: SQLAlchemy async engine with aiomysql driver
- **Pool**: min 10, max 50, pre-ping, 1h recycle
- **TLS**: Enforced on all connections
- **Initialization**: On app startup

#### 6b. Secrets Cache
- **Type**: In-memory TTL cache (1-hour refresh)
- **Secrets**: `table-order/db-credentials`, `table-order/jwt-secret`
- **Pattern**: Double-checked locking (see nfr-design-patterns.md)
- **Fallback in dev**: Load from .env file when `APP_ENV=development`

#### 6c. S3 Client
- **Type**: aioboto3 async S3 client
- **Operations**: generate_presigned_url, head_bucket (health check)
- **Config**: Bucket name and region from environment variables
- **Auth**: IAM role (production) or credentials from .env (development)

---

### 7. Database Models (SQLAlchemy)

#### Base Model
```python
class Base(AsyncAttrs, DeclarativeBase):
    pass

class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(default=func.now())
    updated_at: Mapped[datetime] = mapped_column(default=func.now(), onupdate=func.now())
```

#### Model Hierarchy
```
Base
  ├── Store (TimestampMixin)
  ├── Admin (TimestampMixin)
  ├── Table (TimestampMixin)
  ├── TableSession
  ├── Category (TimestampMixin)
  ├── MenuItem (TimestampMixin)
  ├── Order (TimestampMixin)
  ├── OrderItem
  ├── OrderHistory
  └── LoginAttempt
```

All models include store_id for multi-tenant filtering (except LoginAttempt which uses identifier string).

---

## Component Initialization Order

```
1. Load environment variables
2. Initialize secrets cache
   └── Preload: db-credentials, jwt-secret
3. Initialize database engine (using secrets)
   └── Create connection pool
4. Initialize S3 client
5. Create FastAPI app
   └── Register middleware (reverse order)
   └── Include routers
   └── Attach startup/shutdown hooks
6. Start uvicorn server
```

## Component Shutdown Order

```
1. Stop accepting new requests
2. Wait for in-flight requests (30s timeout)
3. Close S3 client
4. Dispose database engine (close all connections)
5. Exit process
```
