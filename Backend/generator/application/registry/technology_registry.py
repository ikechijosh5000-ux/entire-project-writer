"""
Technology registry.

Single source of truth for every supported technology.
"""

from __future__ import annotations

from generator.application.registry.base_registry import BaseRegistry
from generator.application.registry.technology_catalog import (
    TechnologyCategory,
    TechnologyDefinition,
)


class TechnologyRegistry(BaseRegistry[TechnologyDefinition]):
    def __init__(self) -> None:

        super().__init__()

        self._register_defaults()

    # --------------------------------------------------

    def _register_defaults(self) -> None:

        self.register(
            "python",
            TechnologyDefinition(
                id="python",
                name="Python",
                category=TechnologyCategory.LANGUAGE,
                description="Programming language",
                default=True,
            ),
        )

        self.register(
            "fastapi",
            TechnologyDefinition(
                id="fastapi",
                name="FastAPI",
                category=TechnologyCategory.FRAMEWORK,
                description="Modern async API framework",
                default_dependencies=[
                    "fastapi",
                    "uvicorn",
                    "pydantic",
                ],
            ),
        )

        self.register(
            "postgresql",
            TechnologyDefinition(
                id="postgresql",
                name="PostgreSQL",
                category=TechnologyCategory.DATABASE,
                description="Relational database",
                default_dependencies=[
                    "sqlalchemy",
                    "asyncpg",
                    "alembic",
                ],
            ),
        )

        self.register(
            "redis",
            TechnologyDefinition(
                id="redis",
                name="Redis",
                category=TechnologyCategory.CACHE,
                description="Caching server",
                default_dependencies=[
                    "redis",
                ],
            ),
        )

        self.register(
            "celery",
            TechnologyDefinition(
                id="celery",
                name="Celery",
                category=TechnologyCategory.TASK_QUEUE,
                description="Background task queue",
                default_dependencies=[
                    "celery",
                ],
            ),
        )
