"""FastAPI main application."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from api.middleware import log_requests_middleware, setup_cors, setup_rate_limiting
from api.routes import books, changes, health
from core.config import settings
from core.logging import get_logger
from database.connection import DatabaseManager, init_db

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.

    Handles startup and shutdown events.
    """
    # Startup
    logger.info("application_startup", environment=settings.environment.value)

    # Initialize database connections
    init_db()
    DatabaseManager.get_async_client()

    logger.info("database_initialized")

    yield

    # Shutdown
    logger.info("application_shutdown")

    # Close database connections
    await DatabaseManager.close_async_client()
    DatabaseManager.disconnect_sync()

    logger.info("database_connections_closed")


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Production-grade web crawling system for books.toscrape.com",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Setup middleware
setup_cors(app)
setup_rate_limiting(app)
app.middleware("http")(log_requests_middleware)

# Include routers
app.include_router(health.router)
app.include_router(books.router)
app.include_router(changes.router)


@app.get("/")
async def root():
    """Root endpoint."""
    return JSONResponse(
        content={
            "message": "Books to Scrape API",
            "version": settings.app_version,
            "docs": "/docs",
            "health": "/health",
        }
    )


# Exception handlers
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    logger.error(
        "unhandled_exception",
        path=request.url.path,
        error=str(exc),
        exc_type=type(exc).__name__,
    )

    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "message": "An unexpected error occurred",
            "detail": str(exc) if settings.debug else None,
        },
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.is_development,
        log_level=settings.log_level.lower(),
    )
