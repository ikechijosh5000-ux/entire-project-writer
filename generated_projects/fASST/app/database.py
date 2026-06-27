"""
Database module for the FastAPI Todo API.

Provides:
- Async SQLAlchemy engine
- Session factory (`AsyncSessionLocal`)
- Declarative base class (`Base`)
- FastAPI dependency (`get_db`) that yields an async session
- Helper to create the database tables (used by Alembic & tests)
"""

import os
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# ----------------------------------------------------------------------
# Configuration
# ----------------------------------------------------------------------
# The DATABASE_URL can be overridden via environment variable.
# Default is a local SQLite database using the aiosqlite driver.
# For production replace it with a PostgreSQL URL, e.g.:
#   postgresql+asyncpg://user:password@db-host:5432/tododb
DATABASE_URL = os.getenv(
    "DATABASE_URL", "sqlite+aiosqlite:///./todo.db"
)

# ----------------------------------------------------------------------
# Engine & Session
# ----------------------------------------------------------------------
# `future=True` enables 2.0 style usage and ensures forward‑compatible
# behavior. `echo=False` silences SQL logging in production; set to True
# for debugging.
engine = create_async_engine(
    DATABASE_URL, echo=False, future=True
)

# `expire_on_commit=False` keeps objects usable after a commit without
# needing a refresh, which is convenient for typical CRUD operations.
AsyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)

# Base class for model declarations.
Base = declarative_base()


# ----------------------------------------------------------------------
# Dependency
# ----------------------------------------------------------------------
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency that provides a single async DB session per request.
    The session is automatically closed after the request finishes.
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


# ----------------------------------------------------------------------
# Utility (optional)
# ----------------------------------------------------------------------
async def init_db() -> None:
    """
    Create all tables defined in `Base.metadata`.
    This is useful for quick local development or test setups
    where Alembic migrations are not yet applied.
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)