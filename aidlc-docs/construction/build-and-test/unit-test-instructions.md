# Unit Test Execution

## Backend Unit Tests

### Prerequisites
```bash
cd backend
source venv/bin/activate
pip install -r requirements-dev.txt
```

Note: Backend tests use SQLite in-memory database (no MySQL required).

### Run All Backend Tests
```bash
cd backend
pytest tests/ -v
```

### Run with Coverage
```bash
pytest tests/ --cov=app --cov-report=term-missing -v
```

### Run Specific Test Modules
```bash
# Models
pytest tests/test_models/ -v

# Auth service and rate limiter
pytest tests/test_auth/test_service.py -v
pytest tests/test_auth/test_rate_limiter.py -v

# Auth router (API endpoints)
pytest tests/test_auth/test_router.py -v

# Middleware and dependencies
pytest tests/test_middleware/ -v
pytest tests/test_common/ -v

# Store
pytest tests/test_store/ -v

# Menu
pytest tests/test_menu/ -v

# Table (session complete, archival)
pytest tests/test_table/ -v

# Order (creation, status transitions)
pytest tests/test_order/ -v
```

### Expected Results

| Module | Tests | Description |
|--------|-------|-------------|
| test_models | 6 | Entity creation, relationships, constraints |
| test_auth/test_service | 5 | Admin/table login, password hashing |
| test_auth/test_rate_limiter | 6 | Progressive delay algorithm |
| test_auth/test_router | 7 | Login endpoints, token verify, validation |
| test_middleware | 4 | Security headers, request ID, error codes |
| test_common | 5 | JWT validation, token payload, store access |
| test_store | 3 | Store retrieval, not found, unauthorized |
| test_menu/test_service | 5 | Category/item CRUD, soft-delete, protection |
| test_menu/test_router | 3 | Category/item endpoints |
| test_table/test_service | 3 | Session complete, archival, delete protection |
| test_table/test_router | 2 | Table create, list |
| test_order/test_service | 6 | Order create, status transitions, soft-delete |
| test_order/test_router | 3 | Order endpoint, validation, auth |
| **Total** | **58** | |

### Expected Coverage
- Target: >80% line coverage
- Critical paths (auth, order creation, session complete): >90%

## Frontend Tests

### Prerequisites
```bash
cd frontend
npm install
```

### Run Frontend Tests
```bash
cd frontend
npm test
```

### Run with Coverage
```bash
npm run test:coverage
```

### Test Report Location
- Backend: Terminal output + `htmlcov/` (if using `--cov-report=html`)
- Frontend: Terminal output + `coverage/` directory
