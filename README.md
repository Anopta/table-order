# Table Order Service

A digital table ordering platform for restaurants. Customers order from a tablet at their table, and staff manage orders in real-time from an admin dashboard.

## Features

**Customer Side**
- Auto-login table tablets (no manual login after setup)
- Menu browsing with categories and images
- Cart with localStorage persistence
- Order creation with live status updates (SSE)
- Snake game to play while waiting
- Chat with restaurant staff or table guests

**Admin Side**
- Real-time order dashboard with SSE live updates
- Order status management (Pending > Preparing > Completed)
- Table session lifecycle (setup, complete, history)
- Menu management with image upload
- Customer chat support

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Backend | Python 3.12, FastAPI, SQLAlchemy, Alembic |
| Frontend | React 18, TypeScript, Redux Toolkit, Tailwind CSS |
| Database | SQLite (dev) / MySQL (prod) |
| Real-time | Server-Sent Events (SSE) + WebSocket (chat) |

## Quick Start (Local)

### Prerequisites
- Python 3.12+
- Node.js 18+

### Backend
```bash
cd backend
cp .env.example .env
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python seed.py             # Create DB + demo data
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev                # Dev server on http://localhost:3000
# OR
npm run build              # Build for production (served by backend)
```

### Access
| Page | URL |
|------|-----|
| Customer Menu | http://localhost:8000/customer/menu |
| Admin Login | http://localhost:8000/admin/login |
| API Docs | http://localhost:8000/docs |

### Demo Credentials
| Role | Credentials |
|------|------------|
| Admin | Store ID: `1`, Username: `admin`, Password: `admin1234` |
| Table Tablet | Store ID: `1`, Table: `1`-`5`, Password: `table1234` |

## Docker

```bash
docker-compose up
```

Open http://localhost:8000

## Project Structure

```
backend/
  app/
    auth/          # JWT authentication (admin + tablet)
    store/         # Store data access
    menu/          # Category and menu item CRUD
    table/         # Table management, session lifecycle
    order/         # Order CRUD, SSE streaming
    chat/          # WebSocket chat (table + restaurant)
    common/        # Exceptions, logging, S3, dependencies
    middleware/     # Error handler, security headers, request ID
    models/        # SQLAlchemy models (10 entities)
    health/        # Health check endpoint
  alembic/         # Database migrations
  tests/           # pytest test suite
  seed.py          # Demo data seeder

frontend/
  src/
    api/           # Axios API client + endpoint modules
    app/           # Redux store, router
    features/
      auth/        # Login, auto-login guard
      menu/        # Menu page, category sidebar, item cards
      cart/        # Cart page, localStorage middleware
      orders/      # Order history with live SSE updates
      dashboard/   # Admin order dashboard with SSE
      table-management/  # Table setup, session complete
      menu-management/   # Menu CRUD with image upload
      games/       # Snake game
      chat/        # Customer + admin chat
    components/    # Shared UI (Loading, Error, Toast)
    layouts/       # Customer + Admin layouts
```

## API Endpoints (29 total)

- **Auth** (4): Admin login, table login, verify token, logout
- **Store** (1): Get store details
- **Menu** (11): Category CRUD, item CRUD, reorder, upload image, S3 URL
- **Table** (7): CRUD, complete session, history
- **Order** (6): Create, list, get, update status, delete, SSE stream
- **Chat**: WebSocket at `/ws/chat/{store_id}` and `/ws/chat/{store_id}/{table}`
- **Health**: GET /health

## License

MIT
