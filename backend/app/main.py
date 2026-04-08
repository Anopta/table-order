import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.auth.router import router as auth_router
from app.chat.router import router as chat_router
from app.common.logging import setup_logging, get_logger
from app.menu.router import router as menu_router
from app.order.router import router as order_router
from app.store.router import router as store_router
from app.table.router import router as table_router
from app.config import settings
from app.database import engine
from app.health.router import router as health_router
from app.middleware.error_handler import GlobalErrorHandlerMiddleware
from app.middleware.request_id import RequestIDMiddleware
from app.middleware.request_logging import RequestLoggingMiddleware
from app.middleware.security_headers import SecurityHeadersMiddleware

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    logger.info("Starting application", env=settings.app_env)

    if settings.is_production:
        from app.common.secrets import load_production_secrets
        await load_production_secrets()

    yield

    logger.info("Shutting down application")
    await engine.dispose()


app = FastAPI(
    title="Table Order Service",
    description="Digital table ordering platform for restaurants",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Middleware registration (last added = outermost = runs first)
app.add_middleware(GlobalErrorHandlerMiddleware)
app.add_middleware(RequestIDMiddleware)
app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type", "Authorization"],
)

# Router inclusion
app.include_router(health_router)
app.include_router(auth_router)
app.include_router(store_router)
app.include_router(menu_router)
app.include_router(table_router)
app.include_router(order_router)
app.include_router(chat_router)

# Serve uploaded images
_uploads_dir = Path(__file__).resolve().parent.parent / "uploads"
_uploads_dir.mkdir(exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(_uploads_dir)), name="uploads")

# Serve frontend static files
# Check multiple locations: sibling frontend/dist (dev), or /frontend/dist (Docker)
_frontend_dist = Path(__file__).resolve().parent.parent.parent / "frontend" / "dist"
if not _frontend_dist.exists():
    _frontend_dist = Path(__file__).resolve().parent.parent / "frontend" / "dist"
if not _frontend_dist.exists():
    _frontend_dist = Path("/frontend/dist")
if _frontend_dist.exists():
    app.mount("/assets", StaticFiles(directory=str(_frontend_dist / "assets")), name="static")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        file_path = _frontend_dist / full_path
        if file_path.exists() and file_path.is_file():
            return FileResponse(str(file_path))
        return FileResponse(str(_frontend_dist / "index.html"))
