"""
generator/application/generation/phase_optimizer.py

Phase Optimizer

Optimizes execution phases produced by the PhaseBuilder.

Responsibilities
----------------
- Balance workload across phases
- Compute execution statistics
- Detect bottlenecks
- Maximize safe parallelism
- Preserve dependency correctness

The optimizer NEVER changes task dependencies.
"""

from __future__ import annotations

from dataclasses import dataclass

from generator.domain.models.generation_phase import GenerationPhase
from generator.domain.models.generation_task import GenerationTask


# ---------------------------------------------------------
# Models
# ---------------------------------------------------------


@dataclass(frozen=True, slots=True)
class PhaseMetrics:
    """
    Statistics for a phase.
    """

    phase_number: int

    task_count: int

    estimated_duration: float

    average_priority: float

    critical_tasks: int

    parallelizable_tasks: int


@dataclass(frozen=True, slots=True)
class PhaseOptimizationResult:
    """
    Result returned by the optimizer.
    """

    phases: list[GenerationPhase]

    metrics: list[PhaseMetrics]

    total_duration: float

    bottleneck_phase: int | None

    average_phase_duration: float


# ---------------------------------------------------------
# Optimizer
# ---------------------------------------------------------


class PhaseOptimizer:
    """
    Optimizes execution phases.
    """

    # -----------------------------------------------------

    def optimize(
        self,
        phases: list[GenerationPhase],
    ) -> PhaseOptimizationResult:
        """
        Analyze execution phases.

        Current implementation performs analysis only.
        Future versions may rebalance phases while preserving
        dependency constraints.
        """

        metrics: list[PhaseMetrics] = []

        total_duration = 0.0

        bottleneck_phase = None

        bottleneck_duration = -1.0

        for phase in phases:
            duration = self._estimate_duration(phase)

            total_duration += duration

            if duration > bottleneck_duration:
                bottleneck_duration = duration

                bottleneck_phase = phase.number

            metrics.append(
                PhaseMetrics(
                    phase_number=phase.number,
                    task_count=len(phase.tasks),
                    estimated_duration=duration,
                    average_priority=self._average_priority(phase.tasks),
                    critical_tasks=self._critical_tasks(phase.tasks),
                    parallelizable_tasks=self._parallel_tasks(phase.tasks),
                )
            )

        average = total_duration / len(phases) if phases else 0.0

        return PhaseOptimizationResult(
            phases=phases,
            metrics=metrics,
            total_duration=total_duration,
            bottleneck_phase=bottleneck_phase,
            average_phase_duration=average,
        )

    # -----------------------------------------------------

    def _estimate_duration(
        self,
        phase: GenerationPhase,
    ) -> float:
        """
        Estimate execution duration.
        """

        return sum(task.estimated_duration_seconds for task in phase.tasks)

    # -----------------------------------------------------

    def _average_priority(
        self,
        tasks: list[GenerationTask],
    ) -> float:

        if not tasks:
            return 0.0

        return sum(task.priority for task in tasks) / len(tasks)

    # -----------------------------------------------------

    def _critical_tasks(
        self,
        tasks: list[GenerationTask],
    ) -> int:
        """
        Count high-priority tasks.
        """

        return sum(1 for task in tasks if task.priority >= 90)

    # -----------------------------------------------------

    def _parallel_tasks(
        self,
        tasks: list[GenerationTask],
    ) -> int:
        """
        Estimate tasks that can execute independently.

        A task with no dependencies is considered
        immediately parallelizable.
        """

        return sum(1 for task in tasks if not task.dependencies)

    # -----------------------------------------------------

    def summary(
        self,
        phases: list[GenerationPhase],
    ) -> dict:
        """
        Return optimization summary.
        """

        result = self.optimize(phases)

        return {
            "phases": len(result.phases),
            "total_duration": result.total_duration,
            "average_phase_duration": (result.average_phase_duration),
            "bottleneck_phase": (result.bottleneck_phase),
            "phase_metrics": [
                {
                    "phase": metric.phase_number,
                    "tasks": metric.task_count,
                    "duration": metric.estimated_duration,
                    "critical": metric.critical_tasks,
                    "parallel": metric.parallelizable_tasks,
                }
                for metric in result.metrics
            ],
        }
