"""
generator/domain/models/generation_phase.py

Generation Phase Domain Model

Represents a logical execution stage within a GenerationWorkflow.

A phase groups related GenerationTasks that may execute together,
subject to dependency and execution policy constraints.

Phases themselves contain no execution logic—they are immutable
planning structures consumed by the Execution Engine.
"""

from __future__ import annotations

from enum import StrEnum
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field

from generator.domain.models.generation_task import GenerationTask
from generator.domain.models.task_status import TaskStatus


# ---------------------------------------------------------
# Phase Type
# ---------------------------------------------------------


class PhaseType(StrEnum):
    """
    Defines the logical purpose of a generation phase.
    """

    CORE = "core"

    INFRASTRUCTURE = "infrastructure"

    DOMAIN = "domain"

    REPOSITORY = "repository"

    SERVICE = "service"

    API = "api"

    APPLICATION = "application"

    DOCUMENTATION = "documentation"

    TESTING = "testing"

    CUSTOM = "custom"


# ---------------------------------------------------------
# Generation Phase
# ---------------------------------------------------------


class GenerationPhase(BaseModel):
    """
    Represents one execution phase.

    A phase is a collection of GenerationTasks that are eligible
    to execute together.

    The scheduler decides whether execution is sequential or
    parallel according to the ExecutionPolicy.
    """

    model_config = ConfigDict(
        validate_assignment=True,
        extra="forbid",
    )

    # ---------------------------------------------------------

    id: str = Field(
        default_factory=lambda: str(uuid4()),
    )

    name: str = Field(
        ...,
        min_length=1,
    )

    phase_number: int = Field(
        ...,
        ge=1,
    )

    phase_type: PhaseType = Field(
        default=PhaseType.CUSTOM,
    )

    description: str | None = None

    # ---------------------------------------------------------
    # Tasks
    # ---------------------------------------------------------

    tasks: list[GenerationTask] = Field(
        default_factory=list,
    )

    # ---------------------------------------------------------
    # Scheduling
    # ---------------------------------------------------------

    parallel_execution: bool = Field(
        default=True,
    )

    max_parallel_tasks: int = Field(
        default=4,
        ge=1,
    )

    # ---------------------------------------------------------
    # Dependencies
    # ---------------------------------------------------------

    depends_on_phases: list[int] = Field(
        default_factory=list,
    )

    # ---------------------------------------------------------
    # Metadata
    # ---------------------------------------------------------

    metadata: dict[str, str] = Field(
        default_factory=dict,
    )

    # ---------------------------------------------------------
    # Helper Properties
    # ---------------------------------------------------------

    @property
    def task_count(self) -> int:
        """
        Returns the number of tasks.
        """
        return len(self.tasks)

    @property
    def completed_tasks(self) -> int:
        """
        Number of completed tasks.
        """
        return sum(task.status is TaskStatus.COMPLETED for task in self.tasks)

    @property
    def failed_tasks(self) -> int:
        """
        Number of failed tasks.
        """
        return sum(task.status is TaskStatus.FAILED for task in self.tasks)

    @property
    def pending_tasks(self) -> int:
        """
        Number of pending tasks.
        """
        return sum(
            task.status
            in {
                TaskStatus.PENDING,
                TaskStatus.READY,
                TaskStatus.BLOCKED,
            }
            for task in self.tasks
        )

    @property
    def progress(self) -> float:
        """
        Completion percentage.
        """

        if not self.tasks:
            return 0.0

        return (self.completed_tasks / len(self.tasks)) * 100

    @property
    def estimated_tokens(self) -> int:
        """
        Estimated total token usage.
        """

        return sum(task.estimated_tokens for task in self.tasks)

    @property
    def estimated_duration_seconds(self) -> float:
        """
        Estimated execution time.
        """

        return sum(task.estimated_duration_seconds for task in self.tasks)

    @property
    def ready(self) -> bool:
        """
        Returns True if every task is ready or completed.
        """

        return all(
            task.status
            in {
                TaskStatus.READY,
                TaskStatus.COMPLETED,
            }
            for task in self.tasks
        )

    @property
    def completed(self) -> bool:
        """
        Returns True if every task completed.
        """

        return all(task.status is TaskStatus.COMPLETED for task in self.tasks)

    # ---------------------------------------------------------
    # Task Management
    # ---------------------------------------------------------

    def add_task(
        self,
        task: GenerationTask,
    ) -> None:
        """
        Add a task to the phase.
        """

        self.tasks.append(task)

    def remove_task(
        self,
        task_id: str,
    ) -> None:
        """
        Remove a task by ID.
        """

        self.tasks = [task for task in self.tasks if task.id != task_id]

    def get_task(
        self,
        task_id: str,
    ) -> GenerationTask | None:
        """
        Retrieve a task by ID.
        """

        for task in self.tasks:
            if task.id == task_id:
                return task

        return None

    # ---------------------------------------------------------

    def summary(self) -> dict[str, object]:
        """
        Returns a lightweight summary for
        metrics and logging.
        """

        return {
            "id": self.id,
            "name": self.name,
            "phase": self.phase_number,
            "type": self.phase_type,
            "tasks": self.task_count,
            "completed": self.completed_tasks,
            "failed": self.failed_tasks,
            "progress": round(self.progress, 2),
            "estimated_tokens": self.estimated_tokens,
            "estimated_duration": self.estimated_duration_seconds,
        }
