"""
generator/application/generation/phase_builder.py

Phase Builder

Builds GenerationPhase objects from GenerationTask objects.

Responsibilities
----------------
- Group tasks into phases
- Preserve execution ordering
- Compute phase statistics
- Validate phase consistency

This builder does NOT build the execution graph.
"""

from __future__ import annotations

from dataclasses import dataclass
from collections import defaultdict

from generator.domain.models.generation_phase import GenerationPhase
from generator.domain.models.generation_task import GenerationTask


# ---------------------------------------------------------
# Result
# ---------------------------------------------------------


@dataclass(frozen=True, slots=True)
class PhaseBuildResult:
    """
    Result returned by the builder.
    """

    phases: list[GenerationPhase]

    total_tasks: int

    total_phases: int


# ---------------------------------------------------------
# Builder
# ---------------------------------------------------------


class PhaseBuilder:
    """
    Builds GenerationPhase objects.
    """

    def build(
        self,
        tasks: list[GenerationTask],
    ) -> PhaseBuildResult:
        """
        Group tasks into execution phases.
        """

        grouped: dict[int, list[GenerationTask]] = defaultdict(list)

        for task in tasks:
            grouped[task.phase].append(task)

        phases: list[GenerationPhase] = []

        for phase_number in sorted(grouped):
            phase_tasks = sorted(
                grouped[phase_number],
                key=lambda t: t.priority,
                reverse=True,
            )

            phase = GenerationPhase(
                number=phase_number,
                name=f"Phase {phase_number}",
                tasks=phase_tasks,
            )

            phases.append(phase)

        return PhaseBuildResult(
            phases=phases,
            total_tasks=len(tasks),
            total_phases=len(phases),
        )

    # -----------------------------------------------------

    def phases_only(
        self,
        tasks: list[GenerationTask],
    ) -> list[GenerationPhase]:

        return self.build(tasks).phases

    # -----------------------------------------------------

    def summary(
        self,
        tasks: list[GenerationTask],
    ) -> dict:
        """
        Build summary.
        """

        result = self.build(tasks)

        return {
            "phases": result.total_phases,
            "tasks": result.total_tasks,
            "average_tasks_per_phase": (
                result.total_tasks / result.total_phases if result.total_phases else 0
            ),
            "phase_sizes": [len(phase.tasks) for phase in result.phases],
        }
