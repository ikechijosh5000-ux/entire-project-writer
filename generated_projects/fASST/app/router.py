"""
FastAPI router for the Todo service.

This module defines all CRUD endpoints for Todo items, applying:
- Dependency-injected async DB session
- Proper HTTP status codes
- Detailed error handling
- Response models (Pydantic) for OpenAPI documentation
- Pagination support for list endpoint
- Consistent logging (structlog) for observability
"""

from __future__ import annotations

import logging
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from . import crud, schemas, database

# --------------------------------------------------------------------------- #
# Logger configuration (structlog can be configured globally in the app)
# --------------------------------------------------------------------------- #
logger = logging.getLogger(__name__)

router = APIRouter(
    tags=["todos"],
    responses={status.HTTP_404_NOT_FOUND: {"description": "Todo not found"}},
)


@router.post(
    "/todos",
    response_model=schemas.Todo,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new Todo",
)
async def create_todo(
    todo_in: schemas.TodoCreate,
    db: AsyncSession = Depends(database.get_db),
) -> schemas.Todo:
    """
    Create a Todo item.

    Returns the newly created Todo with its generated ID.
    """
    logger.debug("Creating Todo: %s", todo_in.title)
    todo = await crud.create_todo(db, todo_in)
    logger.info("Todo created with id=%s", todo.id)
    return todo


@router.get(
    "/todos",
    response_model=List[schemas.Todo],
    summary="Retrieve a list of Todos",
)
async def read_todos(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(
        100,
        ge=1,
        le=500,
        description="Maximum number of records to return (max 500)",
    ),
    db: AsyncSession = Depends(database.get_db),
) -> List[schemas.Todo]:
    """
    Retrieve Todos with optional pagination.

    - **skip** - offset from the first record
    - **limit** - maximum number of records returned
    """
    logger.debug("Fetching todos: skip=%s limit=%s", skip, limit)
    todos = await crud.get_todos(db, skip=skip, limit=limit)
    logger.info("Fetched %s todos", len(todos))
    return todos


@router.get(
    "/todos/{todo_id}",
    response_model=schemas.Todo,
    summary="Retrieve a single Todo by ID",
)
async def read_todo(
    todo_id: int,
    db: AsyncSession = Depends(database.get_db),
) -> schemas.Todo:
    """
    Get a Todo by its primary key.

    Raises:
        404 - If the Todo does not exist.
    """
    logger.debug("Fetching Todo with id=%s", todo_id)
    todo = await crud.get_todo(db, todo_id)
    if not todo:
        logger.warning("Todo not found: id=%s", todo_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    return todo


@router.put(
    "/todos/{todo_id}",
    response_model=schemas.Todo,
    summary="Update an existing Todo",
)
async def update_todo(
    todo_id: int,
    todo_in: schemas.TodoUpdate,
    db: AsyncSession = Depends(database.get_db),
) -> schemas.Todo:
    """
    Partially update a Todo.

    Only fields provided in the request body are modified.
    """
    logger.debug("Updating Todo id=%s with %s", todo_id, todo_in.dict(exclude_unset=True))
    db_obj = await crud.get_todo(db, todo_id)
    if not db_obj:
        logger.warning("Attempted update of non-existent Todo id=%s", todo_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    updated = await crud.update_todo(db, db_obj, todo_in)
    logger.info("Todo updated: id=%s", todo_id)
    return updated


@router.delete(
    "/todos/{todo_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a Todo",
)
async def delete_todo(
    todo_id: int,
    db: AsyncSession = Depends(database.get_db),
) -> None:
    """
    Delete a Todo by ID.

    Returns HTTP 204 No Content on success.
    """
    logger.debug("Deleting Todo id=%s", todo_id)
    db_obj = await crud.get_todo(db, todo_id)
    if not db_obj:
        logger.warning("Attempted delete of non-existent Todo id=%s", todo_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    await crud.delete_todo(db, todo_id)
    logger.info("Todo deleted: id=%s", todo_id)
    return None