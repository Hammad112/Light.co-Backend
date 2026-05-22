"""Request/response logging middleware."""

import time
import structlog
from fastapi import Request

logger = structlog.get_logger(__name__)


async def log_requests(request: Request, call_next):
    """Log incoming requests."""
    start_time = time.time()
    
    response = await call_next(request)
    
    duration = time.time() - start_time
    
    logger.info(
        "http_request",
        method=request.method,
        path=request.url.path,
        status_code=response.status_code,
        duration_ms=round(duration * 1000, 2),
    )
    
    return response
