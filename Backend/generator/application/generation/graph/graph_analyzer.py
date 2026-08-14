"""
generator/application/generation/graph/graph_analyzer.py

Graph Analyzer

High-level analysis service for an ExecutionGraph.

This class orchestrates all graph analysis algorithms and returns
a single immutable analysis result that can be consumed by the
Generation Planner, Scheduler, Metrics Engine, and Execution Engine.

Responsibilities
----------------
- Validate graph
- Analyze topology
- Analyze critical path
- Build parallel execution groups
- Produce graph metrics
"""

from __future__ import annotations

from dataclasses import dataclass

from generator.application.generation.graph.critical_path_analyzer import (
    CriticalPathAnalyzer,
    CriticalPathResult,
)
from generator.application.generation.graph.graph_validator import (
    GraphValidator,
    GraphValidationResult,
)
from generator.application.generation.graph.parallel_group_builder import (
    ParallelExecutionPlan,
    ParallelGroupBuilder,
)
from generator.application.generation.graph.topological_sorter import (
    TopologicalSortResult,
    TopologicalSorter,
)
from generator.domain.graph.execution_graph import ExecutionGraph


# ---------------------------------------------------------
# Analysis Result
# ---------------------------------------------------------


@dataclass(frozen=True, slots=True)
class GraphAnalysisResult:
    """
    Complete graph analysis.
    """

    validation: GraphValidationResult

    topology: TopologicalSortResult

    critical_path: CriticalPathResult

    parallel_plan: ParallelExecutionPlan

    node_count: int

    edge_count: int

    root_count: int

    leaf_count: int

    average_dependencies: float

    graph_density: float


# ---------------------------------------------------------
# Analyzer
# ---------------------------------------------------------


class GraphAnalyzer:
    """
    Performs complete graph analysis.
    """

    def __init__(self) -> None:

        self._validator = GraphValidator()

        self._sorter = TopologicalSorter()

        self._critical = CriticalPathAnalyzer()

        self._parallel = ParallelGroupBuilder()

    # -----------------------------------------------------

    def analyze(
        self,
        graph: ExecutionGraph,
    ) -> GraphAnalysisResult:
        """
        Analyze an execution graph.
        """

        validation = self._validator.validate(graph)

        if not validation.valid:
            raise ValueError("Cannot analyze an invalid graph.")

        topology = self._sorter.sort(graph)

        critical = self._critical.analyze(graph)

        parallel = self._parallel.build(graph)

        return GraphAnalysisResult(
            validation=validation,
            topology=topology,
            critical_path=critical,
            parallel_plan=parallel,
            node_count=graph.node_count,
            edge_count=graph.edge_count,
            root_count=graph.root_count,
            leaf_count=graph.leaf_count,
            average_dependencies=self._average_dependencies(graph),
            graph_density=self._graph_density(graph),
        )

    # -----------------------------------------------------

    def _average_dependencies(
        self,
        graph: ExecutionGraph,
    ) -> float:

        if graph.node_count == 0:
            return 0.0

        total = sum(len(node.incoming) for node in graph.nodes.values())

        return total / graph.node_count

    # -----------------------------------------------------

    def _graph_density(
        self,
        graph: ExecutionGraph,
    ) -> float:

        n = graph.node_count

        if n <= 1:
            return 0.0

        max_edges = n * (n - 1)

        return graph.edge_count / max_edges

    # -----------------------------------------------------

    def summary(
        self,
        graph: ExecutionGraph,
    ) -> dict:
        """
        Lightweight summary.
        """

        analysis = self.analyze(graph)

        return {
            "valid": analysis.validation.valid,
            "nodes": analysis.node_count,
            "edges": analysis.edge_count,
            "roots": analysis.root_count,
            "leaves": analysis.leaf_count,
            "workflow_duration": (analysis.critical_path.workflow_duration),
            "critical_tasks": (analysis.critical_path.critical_task_count),
            "parallel_groups": (analysis.parallel_plan.total_groups),
            "max_parallelism": (analysis.parallel_plan.max_parallelism),
            "graph_density": analysis.graph_density,
        }
