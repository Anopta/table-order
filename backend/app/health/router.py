import time
from datetime import UTC, datetime

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.s3 import check_s3_health
from app.database import get_db_session

router = APIRouter(tags=["Health"])


@router.get(
    "/health",
    summary="Health check",
    description="Check the health of the application and its dependencies.",
)
async def health_check(
    db: AsyncSession = Depends(get_db_session),
) -> JSONResponse:
    components: dict = {}
    overall = "healthy"

    # Database probe
    try:
        start = time.monotonic()
        await db.execute(text("SELECT 1"))
        latency_ms = round((time.monotonic() - start) * 1000)
        components["database"] = {"status": "healthy", "latency_ms": latency_ms}
    except Exception:
        components["database"] = {"status": "unhealthy"}
        overall = "unhealthy"

    # S3 probe
    try:
        s3_ok = await check_s3_health()
        components["s3"] = {"status": "healthy" if s3_ok else "unhealthy"}
        if not s3_ok and overall == "healthy":
            overall = "degraded"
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
            "timestamp": datetime.now(UTC).isoformat(),
        },
    )
