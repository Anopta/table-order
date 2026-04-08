# Build Instructions

## Prerequisites

- **Python**: 3.12.x
- **Node.js**: 20.x LTS
- **MySQL**: 8.0 (local or RDS)
- **npm**: 10.x
- **pip**: Latest
- **OS**: Linux (Amazon Linux 2023 for production), macOS/Linux for development

## Environment Setup

### 1. Clone and Navigate
```bash
cd /path/to/aidlc-table-order
```

### 2. Backend Setup

```bash
# Create and activate virtual environment
cd backend
python3.12 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# For development/testing (includes pytest, httpx, etc.)
pip install -r requirements-dev.txt
```

### 3. Backend Environment Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your local values:
# - DB_HOST, DB_PORT, DB_NAME, DB_USERNAME, DB_PASSWORD
# - JWT_SECRET_KEY (any random string for development)
# - S3_BUCKET_NAME, S3_REGION (if testing S3 features)
# - CORS_ORIGINS=http://localhost:3000
# - APP_ENV=development
```

### 4. Database Setup

```bash
# Create MySQL database
mysql -u root -p -e "CREATE DATABASE table_order CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# Run Alembic migrations
cd backend
source venv/bin/activate
alembic upgrade head
```

### 5. Frontend Setup

```bash
cd frontend
npm install
```

## Build All Units

### Backend Build (Verify)
```bash
cd backend
source venv/bin/activate

# Verify Python syntax and imports
python -c "from app.main import app; print('Backend OK')"
```

### Frontend Build (Production)
```bash
cd frontend
npm run build
```

### Expected Build Output
- **Backend**: No compilation needed (Python). Verify imports succeed.
- **Frontend**: `frontend/dist/` directory with optimized static files
  - `dist/index.html`
  - `dist/assets/*.js` (bundled JavaScript)
  - `dist/assets/*.css` (bundled CSS)

## Running Locally

### Start Backend
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Start Frontend (Development)
```bash
cd frontend
npm run dev
# Runs on http://localhost:3000 with API proxy to :8000
```

### Verify
- Backend API docs: http://localhost:8000/docs
- Frontend: http://localhost:3000
- Health check: http://localhost:8000/health

## Troubleshooting

### MySQL Connection Error
- Verify MySQL is running: `mysql -u root -p -e "SELECT 1"`
- Check .env DB_HOST, DB_PORT, DB_USERNAME, DB_PASSWORD

### Alembic Migration Fails
- Ensure database exists: `CREATE DATABASE table_order`
- Check database URL in .env
- Run: `alembic downgrade base && alembic upgrade head` to reset

### Frontend Build Fails
- Delete `node_modules` and reinstall: `rm -rf node_modules && npm install`
- Check Node.js version: `node --version` (must be 20.x)

### Import Errors in Backend
- Ensure virtualenv is activated: `source venv/bin/activate`
- Run from backend directory: `cd backend`
