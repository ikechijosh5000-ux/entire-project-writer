"""
generator/domain/models/generation_workflow.py

Generation Workflow Domain Model

Represents the complete execution plan produced by the
Generation Planner.

A GenerationWorkflow is the root aggregate of the execution
planning domain. It contains every phase, task relationship,
execution policy, scheduling configuration and execution graph
required to generate an entire backend project.

The workflow itself is execution-agnostic.

It does NOT execute anything.

It is consumed by the Execution Engine.
"""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field

from generator.domain.models.execution_policy import ExecutionPolicy
from generator.domain.models.generation_phase import GenerationPhase


class GenerationWorkflow(BaseModel):
    """
    Root execution workflow.

    Represents a complete executable generation plan.
    """

    model_config = ConfigDict(
        validate_assignment=True,
        extra="forbid",
    )

    # ---------------------------------------------------------
    # Identity
    # ---------------------------------------------------------

    id: str = Field(
        default_factory=lambda: str(uuid4()),
    )

    name: str = Field(
        ...,
        min_length=1,
    )

    description: str | None = None

    project_name: str | None = None

    project_type: str | None = None

    version: str = "1.0"

    # ---------------------------------------------------------
    # Workflow
    # ---------------------------------------------------------

    phases: list[GenerationPhase] = Field(
        default_factory=list,
    )

    execution_policy: ExecutionPolicy = Field(
        default_factory=ExecutionPolicy,
    )

    # ---------------------------------------------------------
    # Execution Graph
    # ---------------------------------------------------------

    execution_graph: dict[str, list[str]] = Field(
        default_factory=dict,
        description="Task dependency graph.",
    )

    # ---------------------------------------------------------
    # Metrics
    # ---------------------------------------------------------

    metrics: dict[str, object] = Field(
        default_factory=dict,
    )

    # ---------------------------------------------------------
    # Metadata
    # ---------------------------------------------------------

    metadata: dict[str, str] = Field(
        default_factory=dict,
    )

    tags: list[str] = Field(
        default_factory=list,
    )

    # ---------------------------------------------------------
    # Audit
    # ---------------------------------------------------------

    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    # ---------------------------------------------------------
    # Helper Properties
    # ---------------------------------------------------------

    @property
    def phase_count(self) -> int:
        """
        Total execution phases.
        """
        return len(self.phases)

    @property
    def task_count(self) -> int:
        """
        Total executable tasks.
        """
        return sum(phase.task_count for phase in self.phases)

    @property
    def completed_tasks(self) -> int:
        """
        Total completed tasks.
        """
        return sum(phase.completed_tasks for phase in self.phases)

    @property
    def failed_tasks(self) -> int:
        """
        Total failed tasks.
        """
        return sum(phase.failed_tasks for phase in self.phases)

    @property
    def estimated_tokens(self) -> int:
        """
        Estimated token consumption.
        """
        return sum(phase.estimated_tokens for phase in self.phases)

    @property
    def estimated_duration_seconds(self) -> float:
        """
        Estimated execution time.
        """
        return sum(phase.estimated_duration_seconds for phase in self.phases)

    @property
    def progress(self) -> float:
        """
        Overall completion percentage.
        """

        if self.task_count == 0:
            return 0.0

        return (self.completed_tasks / self.task_count) * 100

    @property
    def completed(self) -> bool:
        """
        Returns True if every phase has completed.
        """

        return all(phase.completed for phase in self.phases)

    # ---------------------------------------------------------
    # Phase Operations
    # ---------------------------------------------------------

    def add_phase(
        self,
        phase: GenerationPhase,
    ) -> None:
        """
        Add a phase.
        """

        self.phases.append(phase)

        self.updated_at = datetime.now(UTC)

    def get_phase(
        self,
        phase_number: int,
    ) -> GenerationPhase | None:
        """
        Retrieve a phase by number.
        """

        for phase in self.phases:
            if phase.phase_number == phase_number:
                return phase

        return None

    def remove_phase(
        self,
        phase_number: int,
    ) -> None:
        """
        Remove a phase.
        """

        self.phases = [
            phase for phase in self.phases if phase.phase_number != phase_number
        ]

        self.updated_at = datetime.now(UTC)

    # ---------------------------------------------------------

    def summary(self) -> dict[str, object]:
        """
        Lightweight workflow summary.
        """

        return {
            "id": self.id,
            "name": self.name,
            "project": self.project_name,
            "project_type": self.project_type,
            "phases": self.phase_count,
            "tasks": self.task_count,
            "completed_tasks": self.completed_tasks,
            "failed_tasks": self.failed_tasks,
            "progress": round(self.progress, 2),
            "estimated_tokens": self.estimated_tokens,
            "estimated_duration": self.estimated_duration_seconds,
        }
