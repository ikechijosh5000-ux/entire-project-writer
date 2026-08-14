"""
generator/application/generation/generation_metrics.py

Generation Metrics

Provides metrics, statistics, and estimates for a GenerationWorkflow.

Responsibilities
----------------
- Workflow statistics
- Graph statistics
- Phase statistics
- Execution estimates
- Token estimates
- Cost estimates
- Parallel execution metrics
"""

from __future__ import annotations

from dataclasses import dataclass
from statistics import mean

from generator.application.generation.graph.graph_analyzer import (
    GraphAnalysisResult,
)
from generator.domain.models.generation_phase import GenerationPhase
from generator.domain.models.generation_task import GenerationTask
from generator.domain.models.generation_workflow import (
    GenerationWorkflow,
)


# ---------------------------------------------------------
# Models
# ---------------------------------------------------------


@dataclass(frozen=True, slots=True)
class GenerationMetrics:
    """
    Aggregated workflow metrics.
    """

    total_tasks: int

    total_phases: int

    total_dependencies: int

    estimated_duration_seconds: float

    critical_tasks: int

    parallel_groups: int

    max_parallelism: int

    graph_density: float

    average_task_duration: float

    average_phase_size: float

    estimated_input_tokens: int

    estimated_output_tokens: int

    estimated_total_tokens: int

    estimated_llm_cost: float


# ---------------------------------------------------------
# Service
# ---------------------------------------------------------


class GenerationMetricsService:
    """
    Computes workflow metrics.
    """

    #
    # Default pricing assumptions.
    #
    # The Generation Planner may override these with
    # provider/model-specific values.
    #

    INPUT_COST_PER_1K = 0.002

    OUTPUT_COST_PER_1K = 0.006

    INPUT_TOKENS_PER_TASK = 2200

    OUTPUT_TOKENS_PER_TASK = 3800

    # -----------------------------------------------------

    def build(
        self,
        workflow: GenerationWorkflow,
        analysis: GraphAnalysisResult,
    ) -> GenerationMetrics:
        """
        Compute workflow metrics.
        """

        tasks = self._tasks(workflow)

        phases = workflow.phases

        input_tokens = len(tasks) * self.INPUT_TOKENS_PER_TASK

        output_tokens = len(tasks) * self.OUTPUT_TOKENS_PER_TASK

        total_tokens = input_tokens + output_tokens

        llm_cost = (input_tokens / 1000) * self.INPUT_COST_PER_1K + (
            output_tokens / 1000
        ) * self.OUTPUT_COST_PER_1K

        return GenerationMetrics(
            total_tasks=len(tasks),
            total_phases=len(phases),
            total_dependencies=sum(len(task.dependencies) for task in tasks),
            estimated_duration_seconds=(analysis.critical_path.workflow_duration),
            critical_tasks=(analysis.critical_path.critical_task_count),
            parallel_groups=(analysis.parallel_plan.total_groups),
            max_parallelism=(analysis.parallel_plan.max_parallelism),
            graph_density=analysis.graph_density,
            average_task_duration=(self._average_task_duration(tasks)),
            average_phase_size=(self._average_phase_size(phases)),
            estimated_input_tokens=input_tokens,
            estimated_output_tokens=output_tokens,
            estimated_total_tokens=total_tokens,
            estimated_llm_cost=round(
                llm_cost,
                4,
            ),
        )

    # -----------------------------------------------------

    def summary(
        self,
        metrics: GenerationMetrics,
    ) -> dict:
        """
        Human-readable metrics.
        """

        return {
            "tasks": metrics.total_tasks,
            "phases": metrics.total_phases,
            "dependencies": metrics.total_dependencies,
            "workflow_duration": (metrics.estimated_duration_seconds),
            "critical_tasks": (metrics.critical_tasks),
            "parallel_groups": (metrics.parallel_groups),
            "max_parallelism": (metrics.max_parallelism),
            "graph_density": (metrics.graph_density),
            "estimated_tokens": (metrics.estimated_total_tokens),
            "estimated_cost": (metrics.estimated_llm_cost),
        }

    # -----------------------------------------------------

    @staticmethod
    def _tasks(
        workflow: GenerationWorkflow,
    ) -> list[GenerationTask]:

        tasks: list[GenerationTask] = []

        for phase in workflow.phases:
            tasks.extend(phase.tasks)

        return tasks

    # -----------------------------------------------------

    @staticmethod
    def _average_task_duration(
        tasks: list[GenerationTask],
    ) -> float:

        if not tasks:
            return 0.0

        return mean(task.estimated_duration_seconds for task in tasks)

    # -----------------------------------------------------

    @staticmethod
    def _average_phase_size(
        phases: list[GenerationPhase],
    ) -> float:

        if not phases:
            return 0.0

        return mean(len(phase.tasks) for phase in phases)
