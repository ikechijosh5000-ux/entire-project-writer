"""
generator/application/generation/workflow_builder.py

Workflow Builder

Builds the complete GenerationWorkflow.

Responsibilities
----------------
- Build execution phases
- Optimize phases
- Build execution graph
- Produce workflow metadata
- Assemble a complete GenerationWorkflow

This is the highest-level builder in the planning layer.
"""

from __future__ import annotations

from dataclasses import dataclass

from generator.application.generation.execution_graph_builder import (
    ExecutionGraphBuilder,
    ExecutionGraphBuildResult,
)
from generator.application.generation.phase_builder import (
    PhaseBuilder,
    PhaseBuildResult,
)
from generator.application.generation.phase_optimizer import (
    PhaseOptimizationResult,
    PhaseOptimizer,
)
from generator.domain.models.generation_task import GenerationTask
from generator.domain.models.generation_workflow import (
    GenerationWorkflow,
)


# ---------------------------------------------------------
# Result
# ---------------------------------------------------------


@dataclass(frozen=True, slots=True)
class WorkflowBuildResult:
    """
    Result returned by WorkflowBuilder.
    """

    workflow: GenerationWorkflow

    graph: ExecutionGraphBuildResult

    phases: PhaseBuildResult

    optimization: PhaseOptimizationResult


# ---------------------------------------------------------
# Builder
# ---------------------------------------------------------


class WorkflowBuilder:
    """
    Builds a complete GenerationWorkflow.
    """

    def __init__(self) -> None:

        self._phase_builder = PhaseBuilder()

        self._optimizer = PhaseOptimizer()

        self._graph_builder = ExecutionGraphBuilder()

    # -----------------------------------------------------

    def build(
        self,
        tasks: list[GenerationTask],
        *,
        name: str = "Generation Workflow",
    ) -> WorkflowBuildResult:
        """
        Build the complete workflow.
        """

        # ---------------------------------------------
        # Build phases
        # ---------------------------------------------

        phase_result = self._phase_builder.build(tasks)

        # ---------------------------------------------
        # Optimize phases
        # ---------------------------------------------

        optimization = self._optimizer.optimize(phase_result.phases)

        # ---------------------------------------------
        # Build execution graph
        # ---------------------------------------------

        graph_result = self._graph_builder.build(tasks)

        # ---------------------------------------------
        # Assemble workflow
        # ---------------------------------------------

        workflow = GenerationWorkflow(
            name=name,
            phases=optimization.phases,
            execution_graph=graph_result.graph,
            metadata={
                "tasks": str(len(tasks)),
                "phases": str(phase_result.total_phases),
                "workflow_duration": str(
                    graph_result.analysis.critical_path.workflow_duration
                ),
                "critical_tasks": str(
                    graph_result.analysis.critical_path.critical_task_count
                ),
                "parallel_groups": str(
                    graph_result.analysis.parallel_plan.total_groups
                ),
            },
        )

        return WorkflowBuildResult(
            workflow=workflow,
            graph=graph_result,
            phases=phase_result,
            optimization=optimization,
        )

    # -----------------------------------------------------

    def workflow_only(
        self,
        tasks: list[GenerationTask],
        *,
        name: str = "Generation Workflow",
    ) -> GenerationWorkflow:
        """
        Convenience wrapper.
        """

        return self.build(
            tasks,
            name=name,
        ).workflow

    # -----------------------------------------------------

    def summary(
        self,
        tasks: list[GenerationTask],
    ) -> dict:
        """
        Workflow summary.
        """

        result = self.build(tasks)

        graph = result.graph.analysis

        return {
            "workflow": result.workflow.name,
            "tasks": len(tasks),
            "phases": result.phases.total_phases,
            "nodes": graph.node_count,
            "edges": graph.edge_count,
            "critical_tasks": (graph.critical_path.critical_task_count),
            "workflow_duration": (graph.critical_path.workflow_duration),
            "parallel_groups": (graph.parallel_plan.total_groups),
            "max_parallelism": (graph.parallel_plan.max_parallelism),
            "graph_density": (graph.graph_density),
        }
