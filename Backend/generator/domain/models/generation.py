"""
generator/domain/models/generation.py

Execution plan for project generation.

A GenerationPlan converts a ProjectBlueprint into executable tasks.

Each task represents one unit of work in the generation pipeline.

The planner—not the LLM—decides the execution order.
"""

from __future__ import annotations

from enum import StrEnum
from pathlib import PurePosixPath

from pydantic import BaseModel, ConfigDict, Field


# ============================================================
# ENUMS
# ============================================================


class TaskStatus(StrEnum):
    PENDING = "pending"
    READY = "ready"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


class TaskType(StrEnum):
    DIRECTORY = "directory"
    FILE = "file"
    REVIEW = "review"
    VALIDATION = "validation"
    REPAIR = "repair"


class TaskPriority(StrEnum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    CRITICAL = "critical"


# ============================================================
# GENERATION TASK
# ============================================================


class GenerationTask(BaseModel):
    """
    Represents a single executable task.
    """

    model_config = ConfigDict(validate_assignment=True)

    id: str

    name: str

    task_type: TaskType

    target: PurePosixPath

    priority: TaskPriority = TaskPriority.NORMAL

    status: TaskStatus = TaskStatus.PENDING

    description: str = ""

    prompt_template: str = ""

    context_builder: str = ""

    validator: str = ""

    retry_limit: int = Field(
        default=3,
        ge=0,
    )

    estimated_prompt_tokens: int = 0

    estimated_completion_tokens: int = 0

    depends_on: list[str] = Field(
        default_factory=list,
    )

    metadata: dict[str, str] = Field(
        default_factory=dict,
    )

    def is_ready(
        self,
        completed_tasks: set[str],
    ) -> bool:

        return all(dependency in completed_tasks for dependency in self.depends_on)


# ============================================================
# GENERATION PLAN
# ============================================================


class GenerationPlan(BaseModel):
    """
    Complete execution plan.
    """

    model_config = ConfigDict(validate_assignment=True)

    tasks: dict[str, GenerationTask] = Field(
        default_factory=dict,
    )

    def add_task(
        self,
        task: GenerationTask,
    ) -> None:

        if task.id in self.tasks:
            raise ValueError(f"Task already exists: {task.id}")

        self.tasks[task.id] = task

    def get_task(
        self,
        task_id: str,
    ) -> GenerationTask:

        return self.tasks[task_id]

    def pending_tasks(
        self,
    ) -> list[GenerationTask]:

        return [
            task for task in self.tasks.values() if task.status == TaskStatus.PENDING
        ]

    def completed_tasks(
        self,
    ) -> list[GenerationTask]:

        return [
            task for task in self.tasks.values() if task.status == TaskStatus.COMPLETED
        ]

    def failed_tasks(
        self,
    ) -> list[GenerationTask]:

        return [
            task for task in self.tasks.values() if task.status == TaskStatus.FAILED
        ]

    def ready_tasks(
        self,
    ) -> list[GenerationTask]:

        completed = {task.id for task in self.completed_tasks()}

        return [task for task in self.pending_tasks() if task.is_ready(completed)]

    @property
    def total_tasks(
        self,
    ) -> int:

        return len(self.tasks)

    @property
    def completed_count(
        self,
    ) -> int:

        return len(self.completed_tasks())

    @property
    def progress(
        self,
    ) -> float:

        if not self.tasks:
            return 0.0

        return (self.completed_count / self.total_tasks) * 100
