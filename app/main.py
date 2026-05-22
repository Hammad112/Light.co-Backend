"""FastAPI application entry point."""

import contextlib
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.config import settings
from app.database import engine, Base
from app.routers import articles, keywords, generate, pipeline, analytics, brand, dashboard
from app.middleware.logging import log_requests
from app.jobs.daily_article import start_scheduler, stop_scheduler
import structlog

# Configure logging
structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ],
    context_class=dict,
    logger_factory=structlog.PrintLoggerFactory(),
)

logger = structlog.get_logger(__name__)


@contextlib.asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan context manager."""
    # Startup
    logger.info("app_startup_started")

    # Create tables
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("database_tables_created")
    except Exception as e:
        logger.warning("database_initialization_failed", error=str(e))

    # Start scheduler
    try:
        start_scheduler()
    except Exception as e:
        logger.warning("scheduler_startup_failed", error=str(e))

    logger.info("app_startup_completed")

    yield

    # Shutdown
    logger.info("app_shutdown_started")
    stop_scheduler()
    try:
        await engine.dispose()
    except Exception as e:
        logger.warning("engine_dispose_failed", error=str(e))
    logger.info("app_shutdown_completed")


# Create FastAPI app
app = FastAPI(
    title="LIGHT Health AI Content OS",
    description="Claude-powered automated blog content system",
    version="1.0.0",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url, "http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add request logging middleware
app.middleware("http")(log_requests)


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "ok",
        "version": "1.0.0",
        "environment": settings.environment,
    }


# Include routers
app.include_router(articles.router)
app.include_router(keywords.router)
app.include_router(generate.router)
app.include_router(pipeline.router)
app.include_router(analytics.router)
app.include_router(brand.router)
app.include_router(dashboard.router)


# Error handlers
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    logger.error("unhandled_exception", error=str(exc))
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=settings.port,
        reload=settings.environment == "development",
    )
