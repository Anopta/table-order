# NFR Requirements - Unit 1: Backend Foundation

## 1. Performance Requirements

### P-01: API Response Time
- **Target**: Average < 500ms for all endpoints
- **Auth endpoints**: < 300ms (excluding bcrypt which adds ~100-200ms)
- **Health check**: < 200ms
- **Measurement**: From request received to response sent (server-side)

### P-02: Database Connection Pool
- **Minimum connections**: 10
- **Maximum connections**: 50
- **Connection timeout**: 30 seconds
- **Pool recycle**: 3600 seconds (1 hour) - prevents stale connections
- **Pool pre-ping**: Enabled - validates connections before use

### P-03: Concurrent Capacity
- **Target**: Handle 50 concurrent table tablets + 5 admin sessions
- **SSE connections**: Up to 5 persistent connections (1 per admin)
- **Async processing**: FastAPI async handlers for non-blocking I/O

---

## 2. Security Requirements

### S-01: Encryption at Rest (SECURITY-01)
- MySQL RDS: Storage encryption enabled (AES-256)
- S3 bucket: Server-side encryption (SSE-S3 or SSE-KMS)

### S-02: Encryption in Transit (SECURITY-01)
- All API traffic: HTTPS/TLS 1.2+
- Database connections: TLS enforced (`ssl_mode=REQUIRED`)
- S3 access: HTTPS only (bucket policy rejects non-TLS)

### S-03: Security Headers (SECURITY-04)
| Header | Value |
|--------|-------|
| Content-Security-Policy | `default-src 'self'` |
| Strict-Transport-Security | `max-age=31536000; includeSubDomains` |
| X-Content-Type-Options | `nosniff` |
| X-Frame-Options | `DENY` |
| Referrer-Policy | `strict-origin-when-cross-origin` |

### S-04: CORS Configuration (SECURITY-08)
- Allowed origins: Explicit whitelist only (configured via environment variable)
- Allowed methods: GET, POST, PUT, DELETE, OPTIONS
- Allowed headers: Content-Type, Authorization
- No wildcard origins on authenticated endpoints

### S-05: Input Validation (SECURITY-05)
- Pydantic schemas enforce type checking and constraints on all endpoints
- String max-length constraints on all fields
- Request body size limit: 1MB (FastAPI middleware)
- Parameterized queries via SQLAlchemy ORM (SQL injection prevention)

### S-06: Authentication & Credentials (SECURITY-12)
- Password hashing: bcrypt with 12 rounds
- JWT: HS256, 16-hour expiry, secret from AWS Secrets Manager
- Progressive rate limiting on login endpoints (BR-03)
- Session cookies: Not used (JWT in Authorization header)
- No hardcoded credentials in source code

### S-07: Access Control (SECURITY-08)
- JWT validation on every protected request (middleware)
- Role-based access: admin vs tablet (BR-11)
- Store isolation: JWT store_id validated against URL store_id (IDOR prevention)
- Deny by default: All routes require auth unless explicitly public

### S-08: Error Handling (SECURITY-15)
- Global error handler catches all unhandled exceptions
- Production responses: Generic error messages only (no stack traces, no internal paths)
- All errors logged with request_id for correlation
- Fail-closed: On auth/validation error, deny access

### S-09: Application Logging (SECURITY-03)
- Structured JSON logging with: timestamp, request_id, level, message, store_id, user_id
- No passwords, tokens, or PII in logs
- Output to stdout (collected by CloudWatch agent)
- Log retention: Minimum 90 days (SECURITY-14)

### S-10: Secrets Management (SECURITY-09, SECURITY-12)
- JWT secret: AWS Secrets Manager
- Database credentials: AWS Secrets Manager
- S3 access: IAM role (no access keys in code)
- No default credentials in any configuration

---

## 3. Reliability Requirements

### R-01: Error Handling Strategy
- All external calls (DB, S3) wrapped in try/except
- Database transactions: explicit commit/rollback
- Connection pool: pre-ping enabled for stale connection detection
- Global exception handler as safety net

### R-02: Health Check Endpoint
- **Endpoint**: `GET /health`
- **Response format**:
```json
{
  "status": "healthy",
  "components": {
    "database": {"status": "healthy", "latency_ms": 5},
    "s3": {"status": "healthy"}
  },
  "timestamp": "2026-04-08T14:30:00Z"
}
```
- DB check: Execute `SELECT 1` query
- S3 check: Verify bucket access with `head_bucket`
- If any component unhealthy: return status "degraded" with HTTP 200
- If database unreachable: return status "unhealthy" with HTTP 503

### R-03: Database Transaction Management
- Read operations: No explicit transaction (autocommit)
- Write operations: Explicit transaction scope
- Session complete (BR-04b): Single transaction wrapping archive + delete + close
- On failure: Automatic rollback, return error to client

### R-04: Graceful Shutdown
- On SIGTERM: Stop accepting new connections
- Drain existing SSE connections
- Close database connection pool
- Exit cleanly within 30 seconds

---

## 4. Maintainability Requirements

### M-01: API Documentation
- FastAPI auto-generated OpenAPI/Swagger at `/docs`
- Enhanced Pydantic schemas with:
  - Field descriptions
  - Example values
  - JSON schema examples for request/response bodies
- Endpoint docstrings with purpose and error conditions

### M-02: Code Organization
- Feature-based module structure (as defined in unit-of-work.md)
- Each module: router.py, service.py, repository.py, schemas.py
- Shared utilities in `common/` directory
- Type hints on all function signatures

### M-03: Database Migrations
- Alembic for all schema changes
- Each migration: descriptive name, upgrade + downgrade functions
- Migrations committed to version control

---

## 5. Monitoring & Alerting (SECURITY-14)

### MON-01: Logging
- All requests logged with method, path, status_code, duration_ms
- Auth failures logged with identifier and attempt count
- Errors logged with full context (excluding sensitive data)
- Log level: INFO in production, DEBUG in development

### MON-02: Metrics (via health check)
- Database connectivity and latency
- S3 accessibility
- Application uptime

### MON-03: Security Event Alerting
- Repeated auth failures (10+ for same identifier) → alert
- Authorization violations (store_id mismatch) → alert
- Rate limit lockouts → log as warning

---

## 6. Security Rule Compliance Summary (Unit 1)

| Rule | Status | Unit 1 Implementation |
|------|--------|----------------------|
| SECURITY-01 | Compliant | RDS encryption, TLS for DB/S3, HTTPS enforced |
| SECURITY-02 | N/A | Load balancer/API gateway configured in Infrastructure Design |
| SECURITY-03 | Compliant | Structured JSON logging, no sensitive data in logs |
| SECURITY-04 | Compliant | All 5 security headers in middleware |
| SECURITY-05 | Compliant | Pydantic validation, parameterized queries, body size limits |
| SECURITY-06 | N/A | IAM policies defined in Infrastructure Design |
| SECURITY-07 | N/A | Network configuration in Infrastructure Design |
| SECURITY-08 | Compliant | JWT auth middleware, RBAC, store isolation, restrictive CORS |
| SECURITY-09 | Compliant | No default credentials, generic error responses, no debug in prod |
| SECURITY-10 | Compliant | Pinned dependencies, lock file, no unused packages |
| SECURITY-11 | Compliant | Auth isolated in dedicated module, rate limiting on public endpoints |
| SECURITY-12 | Compliant | bcrypt, JWT validation, progressive rate limiting, secrets manager |
| SECURITY-13 | N/A | CI/CD and SRI defined in later stages |
| SECURITY-14 | Compliant | Structured logging, 90-day retention, auth failure alerting |
| SECURITY-15 | Compliant | Global error handler, fail-closed, resource cleanup |
