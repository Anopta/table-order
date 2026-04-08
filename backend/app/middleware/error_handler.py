import structlog
from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.common.exceptions import AppException, RateLimitError

logger = structlog.get_logger(__name__)


class GlobalErrorHandlerMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        try:
            response = await call_next(request)
            return response
        except RateLimitError as e:
            return JSONResponse(
                status_code=e.status_code,
                content={
                    "error": {
                        "code": e.error_code,
                        "message": e.user_message,
                    },
                    "request_id": getattr(request.state, "request_id", None),
                },
                headers={"Retry-After": str(e.retry_after)},
            )
        except AppException as e:
            return JSONResponse(
                status_code=e.status_code,
                content={
                    "error": {
                        "code": e.error_code,
                        "message": e.user_message,
                        **({"details": e.details} if e.details else {}),
                    },
                    "request_id": getattr(request.state, "request_id", None),
                },
            )
        except Exception:
            logger.error(
                "Unhandled exception",
                request_id=getattr(request.state, "request_id", None),
                exc_info=True,
            )
            return JSONResponse(
                status_code=500,
                content={
                    "error": {
                        "code": "INTERNAL_ERROR",
                        "message": "An unexpected error occurred",
                    },
                    "request_id": getattr(request.state, "request_id", None),
                },
            )
