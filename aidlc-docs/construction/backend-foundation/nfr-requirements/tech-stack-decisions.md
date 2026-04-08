# Tech Stack Decisions - Unit 1: Backend Foundation

## Runtime

| Component | Version | Rationale |
|-----------|---------|-----------|
| Python | 3.12.x | Latest stable, performance improvements, better typing |
| pip | Latest | Package management |

## Core Framework

| Package | Version (Pin) | Purpose |
|---------|---------------|---------|
| fastapi | ~=0.115.0 | Web framework, async support, OpenAPI auto-docs |
| uvicorn[standard] | ~=0.34.0 | ASGI server |
| pydantic | ~=2.10.0 | Data validation, serialization, schema generation |
| pydantic-settings | ~=2.7.0 | Environment configuration management |

## Database

| Package | Version (Pin) | Purpose |
|---------|---------------|---------|
| sqlalchemy[asyncio] | ~=2.0.36 | Async ORM, model definitions |
| aiomysql | ~=0.2.0 | Async MySQL driver |
| alembic | ~=1.14.0 | Database migrations |

## Authentication & Security

| Package | Version (Pin) | Purpose |
|---------|---------------|---------|
| python-jose[cryptography] | ~=3.3.0 | JWT token creation and validation |
| passlib[bcrypt] | ~=1.7.4 | Password hashing (bcrypt) |
| python-multipart | ~=0.0.18 | Form data parsing (login forms) |

## AWS Integration

| Package | Version (Pin) | Purpose |
|---------|---------------|---------|
| boto3 | ~=1.35.0 | AWS SDK (S3, Secrets Manager) |
| aioboto3 | ~=13.3.0 | Async AWS SDK wrapper |

## Configuration & Utilities

| Package | Version (Pin) | Purpose |
|---------|---------------|---------|
| python-dotenv | ~=1.0.1 | .env file loading (development) |
| structlog | ~=24.4.0 | Structured JSON logging |

## Development & Testing

| Package | Version (Pin) | Purpose |
|---------|---------------|---------|
| pytest | ~=8.3.0 | Test framework |
| pytest-asyncio | ~=0.24.0 | Async test support |
| httpx | ~=0.28.0 | Async HTTP test client (FastAPI TestClient) |
| pytest-cov | ~=6.0.0 | Test coverage reporting |

---

## Configuration Management

### Environment Variables (Non-Sensitive)

| Variable | Description | Example |
|----------|-------------|---------|
| APP_ENV | Environment name | `development`, `production` |
| APP_HOST | Server host | `0.0.0.0` |
| APP_PORT | Server port | `8000` |
| DB_HOST | Database host | `mydb.xxxxx.rds.amazonaws.com` |
| DB_PORT | Database port | `3306` |
| DB_NAME | Database name | `table_order` |
| DB_POOL_MIN | Min pool connections | `10` |
| DB_POOL_MAX | Max pool connections | `50` |
| S3_BUCKET_NAME | S3 bucket for images | `table-order-images` |
| S3_REGION | S3 bucket region | `ap-northeast-2` |
| CORS_ORIGINS | Allowed origins (comma-separated) | `https://myapp.com` |
| LOG_LEVEL | Logging level | `INFO` |

### AWS Secrets Manager (Sensitive)

| Secret Key | Description |
|------------|-------------|
| `table-order/db-credentials` | DB username and password |
| `table-order/jwt-secret` | JWT signing secret key |

### Secret Loading Strategy

```
Application Startup:
  1. Load non-sensitive config from environment variables
  2. Load .env file if APP_ENV == "development" (python-dotenv)
  3. If APP_ENV == "production":
     - Fetch DB credentials from Secrets Manager
     - Fetch JWT secret from Secrets Manager
  4. If APP_ENV == "development":
     - Read DB credentials from .env file
     - Read JWT secret from .env file
  5. Initialize database connection pool
  6. Initialize S3 client
  7. Start uvicorn server
```

---

## Database Configuration

### Connection String Format
```
mysql+aiomysql://{username}:{password}@{host}:{port}/{dbname}?charset=utf8mb4&ssl=true
```

### Pool Configuration
```python
engine = create_async_engine(
    connection_string,
    pool_size=10,          # DB_POOL_MIN
    max_overflow=40,       # DB_POOL_MAX - DB_POOL_MIN
    pool_timeout=30,       # Connection acquisition timeout
    pool_recycle=3600,     # Recycle connections after 1 hour
    pool_pre_ping=True,    # Validate connections before use
    echo=False,            # No SQL logging in production
)
```

---

## S3 Configuration

### Bucket Settings
- **Region**: Configured via `S3_REGION`
- **Encryption**: SSE-S3 (AES-256) default
- **Public access**: Blocked (all public access settings disabled)
- **CORS**: Configured for pre-signed URL uploads from allowed origins

### Pre-Signed URL Settings
- **Expiry**: 300 seconds (5 minutes)
- **Method**: PUT (for upload)
- **Content type**: Restricted to image types (image/jpeg, image/png, image/webp)
- **Max file size**: 5MB (enforced via S3 bucket policy)

### Image Key Format
```
{store_id}/menu/{uuid}.{extension}
```
Example: `1/menu/550e8400-e29b-41d4-a716-446655440000.jpg`

---

## Dependency Pinning Strategy

- **requirements.txt**: Use compatible release operator `~=` for minor version pins
- **requirements-lock.txt**: Full pinned versions generated via `pip freeze`
- Lock file committed to version control (SECURITY-10)
- No `latest` tags or unpinned versions
