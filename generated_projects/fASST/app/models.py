"""SQLAlchemy models for the Todo API.

This module defines the database schema using SQLAlchemy 2.0's
declarative style. The `Base` class is imported from
`app.database` to keep a single source of truth for the metadata
object used by Alembic migrations.

All columns are typed and indexed where appropriate to support
efficient queries in production environments.
"""

from __future__ import annotations

from typing import Optional

from sqlalchemy import Boolean, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class Todo(Base):
    """Model representing a single todo item."""

    __tablename__ = "todos"

    # Primary key – auto‑incremented integer.
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    # Title of the todo – required, indexed for fast look‑ups.
    title: Mapped[str] = mapped_column(String(200), nullable=False, index=True)

    # Optional longer description.
    description: Mapped[Optional[str]] = mapped_column(
        String, nullable=True
    )

    # Completion flag – defaults to ``False``.
    completed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    def __repr__(self) -> str:
        return (
            f"Todo(id={self.id!r}, title={self.title!r}, "
            f"description={self.description!r}, completed={self.completed!r})"
        )