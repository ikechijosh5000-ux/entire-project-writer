"""
Technology definitions.

These are immutable descriptions of supported technologies.

The planner never hardcodes framework information.
"""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class TechnologyCategory(StrEnum):
    LANGUAGE = "language"

    FRAMEWORK = "framework"

    DATABASE = "database"

    ORM = "orm"

    CACHE = "cache"

    AUTHENTICATION = "authentication"

    TASK_QUEUE = "task_queue"

    STORAGE = "storage"

    TESTING = "testing"

    DEPLOYMENT = "deployment"


class TechnologyDefinition(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str

    name: str

    category: TechnologyCategory

    description: str

    default_dependencies: list[str] = Field(
        default_factory=list,
    )

    compatible_with: list[str] = Field(
        default_factory=list,
    )

    incompatible_with: list[str] = Field(
        default_factory=list,
    )

    default: bool = False
