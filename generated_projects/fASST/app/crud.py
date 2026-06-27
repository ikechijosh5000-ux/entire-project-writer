"""
CRUD utilities for the Todo API.

All functions are async and operate on an ``AsyncSession`` provided by the
dependency injection system in ``app.database``.  They return ORM objects
that can be directly serialized by Pydantic models (via ``orm_mode``).

The module follows a clean‑architecture approach:
* No FastAPI imports – pure data‑access layer.
* Explicit type hints for static analysis (mypy strict mode).
* Small, single‑purpose functions that raise ``ValueError`` for
  unexpected situations (e.g., trying to delete a non‑existent record).
"""

from __future__ import annotations

from typing import List, Optional

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from . import models, schemas


# --------------------------------------------------------------------------- #
# READ OPERATIONS
# --------------------------------------------------------------------------- #
async def get_todo(db: AsyncSession, todo_id: int) -> Optional[models.Todo]:
    """
    Retrieve a single ``Todo`` by its primary key.

    Returns ``None`` if the record does not exist.
    """
    stmt = select(models.Todo).where(models.Todo.id == todo_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def get_todos(
    db: AsyncSession, *, skip: int = 0, limit: int = 100
) -> List[models.Todo]:
    """
    Retrieve a list of ``Todo`` objects with pagination support.

    ``skip`` – number of records to bypass (offset).
    ``limit`` – maximum number of records to return.
    """
    stmt = select(models.Todo).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()


# --------------------------------------------------------------------------- #
# CREATE OPERATION
# --------------------------------------------------------------------------- #
async def create_todo(
    db: AsyncSession, todo_in: schemas.TodoCreate
) -> models.Todo:
    """
    Persist a new ``Todo`` instance.

    The function commits the transaction and refreshes the instance so that
    generated fields (e.g., ``id``) are populated before returning.
    """
    todo = models.Todo(**todo_in.model_dump())
    db.add(todo)
    await db.commit()
    await db.refresh(todo)
    return todo


# --------------------------------------------------------------------------- #
# UPDATE OPERATION
# --------------------------------------------------------------------------- #
async def update_todo(
    db: AsyncSession,
    db_obj: models.Todo,
    obj_in: schemas.TodoUpdate,
) -> models.Todo:
    """
    Apply a partial update to an existing ``Todo`` instance.

    ``obj_in`` may contain any subset of fields; only those provided are
    written to the database.
    """
    update_data = obj_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_obj, field, value)

    db.add(db_obj)
    await db.commit()
    await db.refresh(db_obj)
    return db_obj


# --------------------------------------------------------------------------- #
# DELETE OPERATION
# --------------------------------------------------------------------------- #
async def delete_todo(db: AsyncSession, todo_id: int) -> None:
    """
    Delete a ``Todo`` by its primary key.

    Raises:
        ValueError: If the ``Todo`` does not exist.
    """
    # Verify existence first – provides a clear error for callers.
    existing = await get_todo(db, todo_id)
    if existing is None:
        raise ValueError(f"Todo with id={todo_id} does not exist")

    stmt = delete(models.Todo).where(models.Todo.id == todo_id)
    await db.execute(stmt)
    await db.commit()
