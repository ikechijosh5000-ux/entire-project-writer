"""
generator/domain/models/generation_task.py

Generation Task Domain Model

Represents the smallest executable unit within the generation engine.

A GenerationTask is responsible for producing, reviewing, repairing,
validating, or writing a single artifact.

Tasks are immutable workflow definitions.
Runtime state should be managed by the Execution Engine.
"""

from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field

from generator.domain.models.task_status import TaskStatus


# ---------------------------------------------------------
# Task Types
# ---------------------------------------------------------


class TaskType(StrEnum):
    """
    Defines the purpose of a generation task.
    """

    GENERATE = "generate"

    REVIEW = "review"

    REPAIR = "repair"

    VALIDATE = "validate"

    WRITE = "write"

    DOCUMENT = "document"

    TEST = "test"


# ---------------------------------------------------------
# Generation Task
# ---------------------------------------------------------


class GenerationTask(BaseModel):
    """
    Represents a single executable task.

    Tasks are intentionally framework-independent.
    They may represent generation, validation,
    repair or documentation work.
    """

    model_config = ConfigDict(
        validate_assignment=True,
        extra="forbid",
    )

    # -----------------------------------------------------

    id: str = Field(
        default_factory=lambda: str(uuid4()),
        description="Unique task identifier.",
    )

    name: str = Field(
        ...,
        min_length=1,
        description="Human-readable task name.",
    )

    task_type: TaskType = Field(
        ...,
        description="Task category.",
    )

    file_path: str = Field(
        ...,
        description="Target file.",
    )

    phase: int = Field(
        default=1,
        ge=1,
        description="Execution phase.",
    )

    priority: int = Field(
        default=100,
        ge=0,
        le=1000,
    )

    status: TaskStatus = Field(
        default=TaskStatus.PENDING,
    )

    # -----------------------------------------------------
    # Dependency Information
    # -----------------------------------------------------

    dependencies: list[str] = Field(
        default_factory=list,
        description="Task IDs required before execution.",
    )

    optional_dependencies: list[str] = Field(
        default_factory=list,
    )

    # -----------------------------------------------------
    # Execution
    # -----------------------------------------------------

    estimated_tokens: int = Field(
        default=0,
        ge=0,
    )

    estimated_duration_seconds: float = Field(
        default=0,
        ge=0,
    )

    retry_count: int = Field(
        default=0,
        ge=0,
    )

    max_retries: int = Field(
        default=3,
        ge=0,
    )

    # -----------------------------------------------------
    # Metadata
    # -----------------------------------------------------

    prompt_template: str | None = None

    context_id: str | None = None

    template_id: str | None = None

    review_profile: str | None = None

    validation_profile: str | None = None

    repair_profile: str | None = None

    # -----------------------------------------------------
    # Audit
    # -----------------------------------------------------

    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    metadata: dict[str, str] = Field(
        default_factory=dict,
    )

    # -----------------------------------------------------
    # Helper Properties
    # -----------------------------------------------------

    @property
    def ready(self) -> bool:
        """
        Returns True if the task can be executed.
        """
        return self.status is TaskStatus.READY

    @property
    def completed(self) -> bool:
        """
        Returns True if the task completed successfully.
        """
        return self.status is TaskStatus.COMPLETED

    @property
    def failed(self) -> bool:
        """
        Returns True if the task failed.
        """
        return self.status is TaskStatus.FAILED

    @property
    def running(self) -> bool:
        """
        Returns True while execution is active.
        """
        return self.status is TaskStatus.RUNNING

    @property
    def can_retry(self) -> bool:
        """
        Returns True if another retry is permitted.
        """
        return self.failed and self.retry_count < self.max_retries

    @property
    def has_dependencies(self) -> bool:
        """
        Returns True if prerequisite tasks exist.
        """
        return bool(self.dependencies)

    @property
    def dependency_count(self) -> int:
        """
        Returns the number of required dependencies.
        """
        return len(self.dependencies)

    # -----------------------------------------------------

    def mark_ready(self) -> None:
        """
        Mark task as ready for execution.
        """
        self.status = TaskStatus.READY
        self.updated_at = datetime.now(UTC)

    def mark_running(self) -> None:
        """
        Mark task as executing.
        """
        self.status = TaskStatus.RUNNING
        self.updated_at = datetime.now(UTC)

    def mark_completed(self) -> None:
        """
        Mark task as successfully completed.
        """
        self.status = TaskStatus.COMPLETED
        self.updated_at = datetime.now(UTC)

    def mark_failed(self) -> None:
        """
        Mark task as failed.
        """
        self.status = TaskStatus.FAILED
        self.updated_at = datetime.now(UTC)

    def increment_retry(self) -> None:
        """
        Increment retry counter.
        """
        self.retry_count += 1
        self.status = TaskStatus.RETRYING
        self.updated_at = datetime.now(UTC)

    # -----------------------------------------------------

    def model_summary(self) -> dict[str, object]:
        """
        Returns a lightweight representation for
        logging and dashboards.
        """

        return {
            "id": self.id,
            "name": self.name,
            "type": self.task_type,
            "phase": self.phase,
            "status": self.status,
            "priority": self.priority,
            "dependencies": len(self.dependencies),
            "tokens": self.estimated_tokens,
        }
