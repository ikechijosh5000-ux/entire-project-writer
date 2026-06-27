from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class TodoBase(BaseModel):
    """
    Shared attributes for Todo objects.
    """
    title: str = Field(..., max_length=200, description="Title of the todo item")
    description: Optional[str] = Field(
        default=None, description="Optional detailed description"
    )
    completed: bool = Field(default=False, description="Completion status")


class TodoCreate(TodoBase):
    """
    Schema used when creating a new Todo.
    Inherits all fields from TodoBase.
    """
    pass


class TodoUpdate(BaseModel):
    """
    Schema used for partial updates.
    All fields are optional so that clients can send only the
    attributes they want to change.
    """
    title: Optional[str] = Field(
        default=None, max_length=200, description="Updated title"
    )
    description: Optional[str] = Field(
        default=None, description="Updated description"
    )
    completed: Optional[bool] = Field(
        default=None, description="Updated completion status"
    )

    model_config = ConfigDict(extra="forbid")


class TodoInDBBase(TodoBase):
    """
    Base schema that includes DB-generated fields.
    """
    id: int = Field(..., description="Database identifier of the todo")

    model_config = ConfigDict(from_attributes=True)


class Todo(TodoInDBBase):
    """
    Schema returned to the client.
    """
    pass