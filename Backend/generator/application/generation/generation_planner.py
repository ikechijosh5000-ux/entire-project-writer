""" "
generator/application/generation/generation_planner.py

Generation Planner

Public entry point for the planning subsystem.

Responsibilities
----------------
- Coordinate planning services
- Build a complete GenerationWorkflow
- Produce graph analysis
- Produce workflow metrics
- Return an execution-ready planning result

This class intentionally contains no business logic. It orchestrates
specialized builders and analyzers.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, UTC

from generator.application.generation.generation_metrics import (
    GenerationMetrics,
    GenerationMetricsService,
)
from generator.application.generation.workflow_builder import (
    WorkflowBuilder,
)
from generator.domain.models.generation_task import GenerationTask
from generator.domain.models.generation_workflow import (
    GenerationWorkflow,
)


# ---------------------------------------------------------
# Result
# ---------------------------------------------------------


@dataclass(frozen=True, slots=True)
class GenerationPlanningResult:
    """
    Complete result produced by the GenerationPlanner.
    """

    workflow: GenerationWorkflow

    metrics: GenerationMetrics

    created_at: datetime

    planner_version: str = "1.0.0"


# ---------------------------------------------------------
# Planner
# ---------------------------------------------------------


class GenerationPlanner:
    """
    Public façade for the planning subsystem.
    """

    def __init__(self) -> None:

        self._workflow_builder = WorkflowBuilder()

        self._metrics_service = GenerationMetricsService()

    # -----------------------------------------------------

    def plan(
        self,
        tasks: list[GenerationTask],
        *,
        workflow_name: str = "Generation Workflow",
    ) -> GenerationPlanningResult:
        """
        Build a complete execution-ready workflow.
        """

        workflow_result = self._workflow_builder.build(
            tasks,
            name=workflow_name,
        )

        metrics = self._metrics_service.build(
            workflow_result.workflow,
            workflow_result.graph.analysis,
        )

        return GenerationPlanningResult(
            workflow=workflow_result.workflow,
            metrics=metrics,
            created_at=datetime.now(UTC),
        )

    # -----------------------------------------------------

    def workflow(
        self,
        tasks: list[GenerationTask],
    ) -> GenerationWorkflow:
        """
        Return only the workflow.
        """

        return self.plan(tasks).workflow

    # -----------------------------------------------------

    def metrics(
        self,
        tasks: list[GenerationTask],
    ) -> GenerationMetrics:
        """
        Return only workflow metrics.
        """

        return self.plan(tasks).metrics

    # -----------------------------------------------------

    def summary(
        self,
        tasks: list[GenerationTask],
    ) -> dict:
        """
        High-level planning summary.
        """

        result = self.plan(tasks)

        metrics = result.metrics

        return {
            "planner_version": result.planner_version,
            "created_at": (result.created_at.isoformat()),
            "workflow": result.workflow.name,
            "tasks": metrics.total_tasks,
            "phases": metrics.total_phases,
            "critical_tasks": (metrics.critical_tasks),
            "parallel_groups": (metrics.parallel_groups),
            "workflow_duration": (metrics.estimated_duration_seconds),
            "estimated_tokens": (metrics.estimated_total_tokens),
            "estimated_cost": (metrics.estimated_llm_cost),
        }
