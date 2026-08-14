"""
generator/domain/models/execution_policy.py

Execution policy definitions.

This module defines how the generation engine executes tasks.
It controls concurrency, retry behaviour, timeouts, checkpointing,
failure handling, and execution constraints.

The execution policy is immutable once created and can safely be
shared across the entire execution pipeline.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class ExecutionPolicy(BaseModel):
    """
    Global execution configuration for the Generation Engine.

    Every execution workflow receives one ExecutionPolicy.

    The planner, scheduler and execution engine should never
    hardcode execution behaviour. They always consult this model.
    """

    model_config = ConfigDict(
        frozen=True,
        validate_assignment=True,
        extra="forbid",
    )

    # ---------------------------------------------------------
    # Parallelism
    # ---------------------------------------------------------

    max_parallel_tasks: int = Field(
        default=4,
        ge=1,
        description="Maximum number of tasks that may execute simultaneously.",
    )

    max_parallel_phases: int = Field(
        default=1,
        ge=1,
        description="Maximum phases that may execute concurrently.",
    )

    # ---------------------------------------------------------
    # Retry Policy
    # ---------------------------------------------------------

    retry_limit: int = Field(
        default=3,
        ge=0,
        le=20,
        description="Maximum retry attempts for a failed task.",
    )

    retry_backoff_seconds: float = Field(
        default=2.0,
        ge=0.0,
        description="Base retry delay.",
    )

    exponential_backoff: bool = Field(
        default=True,
        description="Whether retries use exponential backoff.",
    )

    # ---------------------------------------------------------
    # Timeouts
    # ---------------------------------------------------------

    task_timeout_seconds: int = Field(
        default=600,
        gt=0,
        description="Maximum runtime allowed for a single task.",
    )

    workflow_timeout_seconds: int = Field(
        default=7200,
        gt=0,
        description="Maximum runtime allowed for an entire workflow.",
    )

    # ---------------------------------------------------------
    # Failure Behaviour
    # ---------------------------------------------------------

    fail_fast: bool = Field(
        default=False,
        description="Stop the workflow immediately when a task fails.",
    )

    continue_on_optional_failure: bool = Field(
        default=True,
        description="Continue execution if an optional task fails.",
    )

    cancel_remaining_tasks_on_failure: bool = Field(
        default=False,
        description="Cancel all remaining tasks after a fatal failure.",
    )

    # ---------------------------------------------------------
    # Validation
    # ---------------------------------------------------------

    validate_before_execution: bool = Field(
        default=True,
    )

    validate_after_execution: bool = Field(
        default=True,
    )

    run_review_engine: bool = Field(
        default=True,
    )

    run_repair_engine: bool = Field(
        default=True,
    )

    # ---------------------------------------------------------
    # Checkpointing
    # ---------------------------------------------------------

    enable_checkpointing: bool = Field(
        default=True,
    )

    checkpoint_after_phase: bool = Field(
        default=True,
    )

    checkpoint_after_task: bool = Field(
        default=False,
    )

    # ---------------------------------------------------------
    # Logging
    # ---------------------------------------------------------

    enable_metrics: bool = Field(
        default=True,
    )

    enable_execution_log: bool = Field(
        default=True,
    )

    enable_task_history: bool = Field(
        default=True,
    )

    # ---------------------------------------------------------
    # Resource Limits
    # ---------------------------------------------------------

    max_tokens_per_task: int = Field(
        default=16000,
        ge=100,
    )

    max_memory_mb: int = Field(
        default=2048,
        ge=128,
    )

    # ---------------------------------------------------------
    # Helper Properties
    # ---------------------------------------------------------

    @property
    def retries_enabled(self) -> bool:
        """
        Returns True if retry behaviour is enabled.
        """
        return self.retry_limit > 0

    @property
    def parallel_execution_enabled(self) -> bool:
        """
        Returns True if multiple tasks may execute simultaneously.
        """
        return self.max_parallel_tasks > 1

    @property
    def checkpointing_enabled(self) -> bool:
        """
        Returns True if workflow checkpointing is enabled.
        """
        return self.enable_checkpointing

    @property
    def validation_enabled(self) -> bool:
        """
        Returns True if execution validation is enabled.
        """
        return self.validate_before_execution or self.validate_after_execution

    @property
    def review_enabled(self) -> bool:
        """
        Returns True if generated code should be reviewed.
        """
        return self.run_review_engine

    @property
    def repair_enabled(self) -> bool:
        """
        Returns True if failed reviews should trigger repairs.
        """
        return self.run_repair_engine

    # ---------------------------------------------------------

    def summary(self) -> dict[str, object]:
        """
        Returns a concise execution summary suitable for logging
        or metrics dashboards.
        """

        return {
            "parallel_tasks": self.max_parallel_tasks,
            "retry_limit": self.retry_limit,
            "task_timeout": self.task_timeout_seconds,
            "workflow_timeout": self.workflow_timeout_seconds,
            "fail_fast": self.fail_fast,
            "checkpointing": self.enable_checkpointing,
            "review_engine": self.run_review_engine,
            "repair_engine": self.run_repair_engine,
        }
