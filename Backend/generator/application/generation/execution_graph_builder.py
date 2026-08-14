"""
generator/application/generation/execution_graph_builder.py

Execution Graph Builder

Builds an ExecutionGraph from GenerationTask objects.

Responsibilities
----------------
- Create execution nodes
- Resolve task dependencies
- Create graph edges
- Validate graph integrity
- Produce analysis
- Return a fully prepared ExecutionGraph

This is the bridge between planning and execution.
"""

from __future__ import annotations

from dataclasses import dataclass

from generator.application.generation.graph.graph_analyzer import (
    GraphAnalyzer,
    GraphAnalysisResult,
)
from generator.application.generation.graph.graph_validator import (
    GraphValidator,
)
from generator.domain.graph.execution_edge import (
    EdgeType,
    ExecutionEdge,
)
from generator.domain.graph.execution_graph import ExecutionGraph
from generator.domain.graph.execution_node import ExecutionNode
from generator.domain.models.generation_task import GenerationTask


# ---------------------------------------------------------
# Result
# ---------------------------------------------------------


@dataclass(frozen=True, slots=True)
class ExecutionGraphBuildResult:
    """
    Result returned by the builder.
    """

    graph: ExecutionGraph

    analysis: GraphAnalysisResult


# ---------------------------------------------------------
# Builder
# ---------------------------------------------------------


class ExecutionGraphBuilder:
    """
    Builds an ExecutionGraph from GenerationTasks.
    """

    def __init__(self) -> None:

        self._validator = GraphValidator()

        self._analyzer = GraphAnalyzer()

    # -----------------------------------------------------

    def build(
        self,
        tasks: list[GenerationTask],
    ) -> ExecutionGraphBuildResult:
        """
        Build an execution graph.
        """

        graph = ExecutionGraph()

        node_lookup: dict[str, ExecutionNode] = {}

        # ---------------------------------------------
        # Create Nodes
        # ---------------------------------------------

        for task in tasks:
            node = ExecutionNode(task=task)

            graph.add_node(node)

            node_lookup[task.id] = node

        # ---------------------------------------------
        # Create Edges
        # ---------------------------------------------

        for task in tasks:
            target = node_lookup[task.id]

            for dependency in task.dependencies:
                source = node_lookup.get(dependency)

                if source is None:
                    raise ValueError(
                        f"Unknown dependency '{dependency}' for task '{task.name}'."
                    )

                edge = ExecutionEdge(
                    source=source.id,
                    target=target.id,
                    edge_type=EdgeType.REQUIRED,
                )

                graph.add_edge(edge)

        # ---------------------------------------------
        # Validate
        # ---------------------------------------------

        self._validator.raise_if_invalid(graph)

        # ---------------------------------------------
        # Analyze
        # ---------------------------------------------

        analysis = self._analyzer.analyze(graph)

        return ExecutionGraphBuildResult(
            graph=graph,
            analysis=analysis,
        )

    # -----------------------------------------------------

    def graph_only(
        self,
        tasks: list[GenerationTask],
    ) -> ExecutionGraph:
        """
        Convenience wrapper.
        """

        return self.build(tasks).graph

    # -----------------------------------------------------

    def analysis_only(
        self,
        tasks: list[GenerationTask],
    ) -> GraphAnalysisResult:
        """
        Convenience wrapper.
        """

        return self.build(tasks).analysis

    # -----------------------------------------------------

    def summary(
        self,
        tasks: list[GenerationTask],
    ) -> dict:
        """
        Return build summary.
        """

        result = self.build(tasks)

        analysis = result.analysis

        return {
            "tasks": len(tasks),
            "nodes": analysis.node_count,
            "edges": analysis.edge_count,
            "roots": analysis.root_count,
            "leaves": analysis.leaf_count,
            "critical_tasks": (analysis.critical_path.critical_task_count),
            "parallel_groups": (analysis.parallel_plan.total_groups),
            "workflow_duration": (analysis.critical_path.workflow_duration),
            "graph_density": (analysis.graph_density),
        }
