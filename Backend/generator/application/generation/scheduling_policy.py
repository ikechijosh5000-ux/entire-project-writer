"""
generator/application/generation/scheduling_policy.py

Scheduling Policy

Defines how the Generation Engine schedules execution.

This service is responsible only for scheduling decisions.

It does NOT execute tasks.

Responsibilities
----------------
- Determine whether tasks may execute concurrently
- Enforce phase ordering
- Determine retry scheduling
- Determine execution limits
- Provide scheduling decisions to the Execution Engine
"""

from __future__ import annotations

from dataclasses import dataclass

from generator.domain.models.execution_policy import ExecutionPolicy
from generator.domain.models.generation_phase import GenerationPhase
from generator.domain.models.generation_task import GenerationTask


# ---------------------------------------------------------
# Scheduling Decision
# ---------------------------------------------------------


@dataclass(slots=True)
class SchedulingDecision:
    """
    Result returned by the scheduler.
    """

    execute: bool

    parallel: bool

    max_parallel_tasks: int

    reason: str


# ---------------------------------------------------------
# Scheduling Policy
# ---------------------------------------------------------


class SchedulingPolicy:
    """
    Determines scheduling behaviour.

    This class contains no execution logic.

    It simply answers questions such as:

        Can this task execute?

        Can this phase execute?

        Should retries happen?

        Is parallel execution allowed?
    """

    def __init__(
        self,
        execution_policy: ExecutionPolicy,
    ) -> None:

        self._policy = execution_policy

    # ---------------------------------------------------------

    @property
    def execution_policy(self) -> ExecutionPolicy:
        return self._policy

    # ---------------------------------------------------------

    def allow_parallel_execution(
        self,
        phase: GenerationPhase,
    ) -> bool:
        """
        Returns True if a phase may execute
        in parallel.
        """

        if not self._policy.parallel_execution_enabled:
            return False

        return phase.parallel_execution

    # ---------------------------------------------------------

    def max_parallel_tasks(
        self,
        phase: GenerationPhase,
    ) -> int:
        """
        Maximum number of parallel tasks.
        """

        return min(
            phase.max_parallel_tasks,
            self._policy.max_parallel_tasks,
        )

    # ---------------------------------------------------------

    def should_retry(
        self,
        task: GenerationTask,
    ) -> bool:
        """
        Determines whether a failed task
        should be retried.
        """

        if not self._policy.retries_enabled:
            return False

        return task.can_retry

    # ---------------------------------------------------------

    def should_checkpoint_after_phase(self) -> bool:
        """
        Whether checkpoints occur after phases.
        """

        return self._policy.checkpoint_after_phase

    # ---------------------------------------------------------

    def should_checkpoint_after_task(self) -> bool:
        """
        Whether checkpoints occur after tasks.
        """

        return self._policy.checkpoint_after_task

    # ---------------------------------------------------------

    def should_validate_before_execution(self) -> bool:
        """
        Validate before execution.
        """

        return self._policy.validate_before_execution

    # ---------------------------------------------------------

    def should_validate_after_execution(self) -> bool:
        """
        Validate after execution.
        """

        return self._policy.validate_after_execution

    # ---------------------------------------------------------

    def should_run_review(self) -> bool:
        """
        Should Review Engine execute?
        """

        return self._policy.review_enabled

    # ---------------------------------------------------------

    def should_run_repair(self) -> bool:
        """
        Should Repair Engine execute?
        """

        return self._policy.repair_enabled

    # ---------------------------------------------------------

    def execution_timeout(
        self,
    ) -> int:
        """
        Workflow timeout.
        """

        return self._policy.workflow_timeout_seconds

    # ---------------------------------------------------------

    def task_timeout(
        self,
    ) -> int:
        """
        Task timeout.
        """

        return self._policy.task_timeout_seconds

    # ---------------------------------------------------------

    def schedule_phase(
        self,
        phase: GenerationPhase,
    ) -> SchedulingDecision:
        """
        Returns scheduling information
        for a phase.
        """

        parallel = self.allow_parallel_execution(phase)

        return SchedulingDecision(
            execute=True,
            parallel=parallel,
            max_parallel_tasks=self.max_parallel_tasks(phase),
            reason="Scheduling policy approved.",
        )

    # ---------------------------------------------------------

    def summary(self) -> dict:
        """
        Returns scheduling summary.
        """

        return {
            "parallel_execution": self._policy.parallel_execution_enabled,
            "max_parallel_tasks": self._policy.max_parallel_tasks,
            "retry_limit": self._policy.retry_limit,
            "checkpointing": self._policy.enable_checkpointing,
            "validation": self._policy.validation_enabled,
            "review": self._policy.review_enabled,
            "repair": self._policy.repair_enabled,
        }
