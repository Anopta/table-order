# NFR Design Patterns - Unit 1: Backend Foundation

## 1. Dependency Injection Pattern

### Pattern: FastAPI Depends() Chain

All services and repositories are injected via FastAPI's dependency injection system, enabling testability and clean separation of concerns.

```
Route Handler
  ├── Depends(get_current_user)        → AuthContext
  ├── Depends(get_db_session)          → AsyncSession
  └── Depends(get_service)             → Service
        └── Depends(get_repository)    → Repository
              └── Depends(get_db_session)
```

### Dependency Definitions

```python
# dependencies.py

async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Yield a database session, auto-close on completion."""
    async with async_session_factory() as session:
        yield session

async def get_current_user(
    token: str = Depends(oauth2_scheme)
) -> TokenPayload:
    """Validate JWT and return decoded payload."""
    return verify_jwt_token(token)

def require_role(allowed_roles: list[str]):
    """Factory: return a dependency that checks role."""
    async def check_role(user: TokenPayload = Depends(get_current_user)):
        if user.role not in allowed_roles:
            raise AuthorizationError("Insufficient permissions")
        return user
    return check_role

async def verify_store_access(
    store_id: int,  # from path parameter
    user: TokenPayload = Depends(get_current_user)
) -> TokenPayload:
    """Verify JWT store_id matches URL store_id (IDOR prevention)."""
    if user.store_id != store_id:
        raise AuthorizationError("Store access denied")
    return user

# Service/Repository injection
async def get_auth_repository(
    session: AsyncSession = Depends(get_db_session)
) -> AuthRepository:
    return AuthRepository(session)

async def get_auth_service(
    repo: AuthRepository = Depends(get_auth_repository)
) -> AuthService:
    return AuthService(repo)
```

### Usage in Routes

```python
@router.post("/orders")
async def create_order(
    store_id: int,
    body: CreateOrderRequest,
    user: TokenPayload = Depends(require_role(["tablet"])),
    _: TokenPayload = Depends(verify_store_access),
    service: OrderService = Depends(get_order_service),
):
    return await service.create_order(store_id, user.table_id, body)
```

---

## 2. Middleware Chain Pattern

### Pattern: Layered Middleware with Order Guarantee

Middleware is registered in a specific order on the FastAPI app. Each middleware wraps the next, forming a chain.

```python
# main.py - Registration order (last registered = outermost = runs first)

app = FastAPI()

# 7. Global Error Handler (outermost - catches everything)
app.add_middleware(GlobalErrorHandlerMiddleware)

# 6. Request ID (early - available to all downstream)
app.add_middleware(RequestIDMiddleware)

# 5. Structured Logging (after request ID)
app.add_middleware(RequestLoggingMiddleware)

# 4. Security Headers (on every response)
app.add_middleware(SecurityHeadersMiddleware)

# 3. CORS (before route processing)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type", "Authorization"],
)

# 2. Rate Limiting (applied selectively via route decorator)
# Implemented as a dependency, not middleware

# 1. Auth + Store Isolation
# Implemented as dependencies via Depends()
```

### Design Decision: Middleware vs Dependencies

| Concern | Implementation | Rationale |
|---------|---------------|-----------|
| CORS | Middleware | Applies to every request |
| Security Headers | Middleware | Applies to every response |
| Request ID | Middleware | Applies to every request |
| Request Logging | Middleware | Applies to every request |
| Global Error Handler | Middleware | Wraps entire pipeline |
| Authentication | Dependency (Depends) | Per-route, some routes are public |
| Rate Limiting | Dependency (Depends) | Only on login routes |
| Store Isolation | Dependency (Depends) | Only on store-scoped routes |

---

## 3. Rate Limiter Pattern

### Pattern: Repository-Backed Progressive Delay

Rate limiting is implemented as a FastAPI dependency that queries the LoginAttempt table.

```python
# rate_limiter.py

class RateLimiter:
    DELAY_MAP = {
        3: 1, 4: 2, 5: 5, 6: 10, 7: 15, 8: 30, 9: 60
    }
    LOCKOUT_THRESHOLD = 10
    LOCKOUT_DURATION = timedelta(minutes=15)
    WINDOW = timedelta(minutes=15)

    async def check(self, identifier: str, repo: AuthRepository) -> None:
        """Raise RateLimitError if blocked, otherwise allow."""
        attempts = await repo.get_recent_failed_attempts(
            identifier, since=utcnow() - self.WINDOW
        )
        consecutive_failures = self._count_consecutive(attempts)

        if consecutive_failures >= self.LOCKOUT_THRESHOLD:
            last_attempt = attempts[0].attempted_at
            unlock_at = last_attempt + self.LOCKOUT_DURATION
            if utcnow() < unlock_at:
                raise RateLimitError(retry_after=(unlock_at - utcnow()).seconds)

        if consecutive_failures in self.DELAY_MAP:
            required_delay = self.DELAY_MAP[consecutive_failures]
            last_attempt = attempts[0].attempted_at
            if (utcnow() - last_attempt).total_seconds() < required_delay:
                raise RateLimitError(retry_after=required_delay)
```

### Usage as Dependency

```python
async def rate_limit_check(
    body: LoginRequest,
    repo: AuthRepository = Depends(get_auth_repository),
):
    identifier = f"store:{body.store_id}:admin:{body.username}"
    await rate_limiter.check(identifier, repo)

@router.post("/auth/admin/login")
async def admin_login(
    body: LoginRequest,
    _: None = Depends(rate_limit_check),
    service: AuthService = Depends(get_auth_service),
):
    return await service.authenticate_admin(body)
```

---

## 4. Global Error Handler Pattern

### Pattern: Exception-to-HTTP Mapping

```python
class GlobalErrorHandlerMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        try:
            response = await call_next(request)
            return response
        except AppException as e:
            # Known application errors - map to HTTP status
            return self._error_response(
                status_code=e.status_code,
                code=e.error_code,
                message=e.user_message,
                request_id=request.state.request_id,
            )
        except Exception as e:
            # Unknown errors - log and return generic 500
            logger.error(
                "Unhandled exception",
                error=str(e),
                request_id=request.state.request_id,
                exc_info=True,
            )
            return self._error_response(
                status_code=500,
                code="INTERNAL_ERROR",
                message="An unexpected error occurred",
                request_id=request.state.request_id,
            )
```

### Exception Hierarchy

```
AppException (base)
  ├── ValidationError (400)
  ├── AuthenticationError (401)
  ├── AuthorizationError (403)
  ├── NotFoundError (404)
  ├── ConflictError (409)
  ├── RateLimitError (429)
  └── InternalError (500)
```

---

## 5. Health Check Pattern

### Pattern: Component Probe with Graceful Degradation

```python
@router.get("/health")
async def health_check(
    db: AsyncSession = Depends(get_db_session),
    s3: S3Client = Depends(get_s3_client),
):
    components = {}
    overall = "healthy"

    # DB probe
    try:
        start = time.monotonic()
        await db.execute(text("SELECT 1"))
        latency = (time.monotonic() - start) * 1000
        components["database"] = {"status": "healthy", "latency_ms": round(latency)}
    except Exception:
        components["database"] = {"status": "unhealthy"}
        overall = "unhealthy"

    # S3 probe
    try:
        await s3.head_bucket(Bucket=settings.s3_bucket_name)
        components["s3"] = {"status": "healthy"}
    except Exception:
        components["s3"] = {"status": "unhealthy"}
        if overall == "healthy":
            overall = "degraded"

    status_code = 200 if overall != "unhealthy" else 503
    return JSONResponse(
        status_code=status_code,
        content={
            "status": overall,
            "components": components,
            "timestamp": utcnow().isoformat(),
        },
    )
```

**Degradation Rules**:
- DB unhealthy → overall "unhealthy" (503) — DB is critical
- S3 unhealthy → overall "degraded" (200) — S3 is not critical for core operations
- All healthy → overall "healthy" (200)

---

## 6. Secrets Caching Pattern

### Pattern: TTL-Based Cache with Background Refresh

```python
class SecretsCache:
    TTL = timedelta(hours=1)

    def __init__(self, client: SecretsManagerClient):
        self._client = client
        self._cache: dict[str, CachedSecret] = {}
        self._lock = asyncio.Lock()

    async def get(self, secret_name: str) -> dict:
        """Return cached secret, refresh if expired."""
        cached = self._cache.get(secret_name)
        if cached and not cached.is_expired(self.TTL):
            return cached.value

        async with self._lock:
            # Double-check after acquiring lock
            cached = self._cache.get(secret_name)
            if cached and not cached.is_expired(self.TTL):
                return cached.value

            value = await self._client.get_secret_value(secret_name)
            self._cache[secret_name] = CachedSecret(
                value=json.loads(value),
                fetched_at=utcnow(),
            )
            return self._cache[secret_name].value

    async def preload(self, secret_names: list[str]) -> None:
        """Load all secrets at startup."""
        for name in secret_names:
            await self.get(name)
```

**Lifecycle**:
1. On startup: `preload()` fetches all secrets
2. On access: Return cached value if < 1 hour old
3. On expired access: Fetch fresh value, update cache
4. Thread-safe: asyncio.Lock prevents concurrent fetches

---

## 7. Async Database Session Pattern

### Pattern: Scoped Session with Auto-Cleanup

```python
# database.py

engine = create_async_engine(
    settings.database_url,
    pool_size=settings.db_pool_min,
    max_overflow=settings.db_pool_max - settings.db_pool_min,
    pool_timeout=30,
    pool_recycle=3600,
    pool_pre_ping=True,
)

async_session_factory = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
```

**Key Behaviors**:
- Session auto-commits on successful request completion
- Session auto-rollbacks on any exception
- Session always closes (connection returned to pool)
- `expire_on_commit=False` prevents lazy-loading issues with async

---

## 8. Structured Logging Pattern

### Pattern: Contextualized JSON Logger

```python
# logging.py

import structlog

def setup_logging(log_level: str = "INFO"):
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(
            getattr(logging, log_level)
        ),
    )

# Request logging middleware binds context per request:
structlog.contextvars.bind_contextvars(
    request_id=request_id,
    store_id=user.store_id,  # after auth
    user_id=user.sub,        # after auth
    method=request.method,
    path=request.url.path,
)
```

**Context Fields (bound per request)**:
- `request_id`: UUID from RequestIDMiddleware
- `store_id`: From JWT after auth
- `user_id`: From JWT after auth
- `method`: HTTP method
- `path`: Request path

**Automatic Fields**:
- `timestamp`: ISO 8601
- `level`: INFO/WARNING/ERROR
