"""Alembic environment configuration.

This file sets up Alembic to work with the async SQLAlchemy engine used in the
FastAPI application.  It loads the project's metadata, configures logging,
and provides both offline and online migration contexts.

The configuration is deliberately minimal and production-ready:
* Uses the same database URL as the application (via the ``DATABASE_URL``
  environment variable).  If the variable is not set, it falls back to the
  SQLite development database defined in ``app/database.py``.
* Imports the ``Base`` metadata from ``app.models`` so that migrations are
  generated against the correct schema.
* Supports both synchronous (offline) and asynchronous (online) migration
  execution.
"""

from __future__ import annotations

import os
import sys
from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool
from sqlalchemy.engine import Connection

# --------------------------------------------------------------------------- #
# Ensure the project root is on the Python path so that imports work.
# --------------------------------------------------------------------------- #
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(BASE_DIR)

# --------------------------------------------------------------------------- #
# Import the application's metadata.
# --------------------------------------------------------------------------- #
from app import models  # noqa: E402  (import after sys.path manipulation)

# --------------------------------------------------------------------------- #
# Alembic Config object, which provides access to the .ini file values.
# --------------------------------------------------------------------------- #
config = context.config

# --------------------------------------------------------------------------- #
# Configure logging using the file-based configuration from alembic.ini.
# --------------------------------------------------------------------------- #
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# --------------------------------------------------------------------------- #
# Set target metadata for 'autogenerate' support.
# --------------------------------------------------------------------------- #
target_metadata = models.Base.metadata

# --------------------------------------------------------------------------- #
# Database URL handling.
# --------------------------------------------------------------------------- #
# Prefer the DATABASE_URL environment variable (used by the FastAPI app).
# If not present, fall back to the SQLite URL defined in alembic.ini.
# --------------------------------------------------------------------------- #
database_url = os.getenv("DATABASE_URL")
if not database_url:
    # The alembic.ini contains a ``sqlalchemy.url`` entry; use it as a fallback.
    database_url = config.get_main_option("sqlalchemy.url")

# Update the Alembic config with the resolved URL so that ``engine_from_config``
# picks it up automatically.
config.set_main_option("sqlalchemy.url", database_url)


# --------------------------------------------------------------------------- #
# Offline migrations (generate SQL scripts without a live DB connection).
# --------------------------------------------------------------------------- #
def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL and does not require a DB
    engine.  The generated SQL is emitted to the console or to a file
    depending on the Alembic command used.
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,  # Detect column type changes
    )

    with context.begin_transaction():
        context.run_migrations()


# --------------------------------------------------------------------------- #
# Online migrations (apply changes directly to the database).
# --------------------------------------------------------------------------- #
def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    Creates an Engine and associates a connection with the Alembic context.
    This uses the synchronous engine because Alembic itself does not yet
    support async execution.  The FastAPI app uses an async engine, but
    migrations are performed synchronously – this is the recommended pattern.
    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:  # type: Connection
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()


# --------------------------------------------------------------------------- #
# Determine which mode to run in.
# --------------------------------------------------------------------------- #
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
