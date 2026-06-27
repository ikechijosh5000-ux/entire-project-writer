import os
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
import uvicorn

from app.router import router as todo_router
from app.database import engine, Base

# Logging configuration (JSON structured logs for production)
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
logging.basicConfig(
    level=LOG_LEVEL,
    format='{"time":"%(asctime)s","level":"%(levelname)s","name":"%(name)s","message":"%(message)s"}',
)
logger = logging.getLogger("fastapi-todo-api")

# FastAPI application definition
app = FastAPI(
    title="Todo API",
    version="1.0.0",
    description="A production-ready RESTful Todo service built with FastAPI, SQLAlchemy and Alembic.",
    openapi_url="/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS (adjust origins for your environment)
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "*").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple request-id middleware for tracing
class RequestIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = request.headers.get("X-Request-ID", os.urandom(8).hex())
        response: Response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response

app.add_middleware(RequestIDMiddleware)

# Include API routers
app.include_router(todo_router, prefix="/api/v1")

# Startup / shutdown events
@app.on_event("startup")
async def on_startup() -> None:
    """
    Create database tables if they do not exist.
    In production you would rely on Alembic migrations,
    but this ensures a smooth first-run for local/dev environments.
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Application startup complete.")

@app.on_event("shutdown")
async def on_shutdown() -> None:
    """Graceful shutdown hook."""
    await engine.dispose()
    logger.info("Application shutdown complete.")

# Entry point for `python -m uvicorn` or direct execution
if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", 8000)),
        reload=os.getenv("DEBUG", "true").lower() == "true",
        log_level=LOG_LEVEL.lower(),
    )