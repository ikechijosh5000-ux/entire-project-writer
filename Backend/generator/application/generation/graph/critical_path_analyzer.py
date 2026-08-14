"""
generator/application/generation/graph/critical_path_analyzer.py

Critical Path Analyzer

Computes scheduling metrics for an ExecutionGraph.

Responsibilities
----------------
- Compute earliest start times
- Compute latest start times
- Compute slack
- Identify critical path
- Compute workflow duration

The graph MUST already be a valid DAG.
"""

from __future__ import annotations

from dataclasses import dataclass

from generator.domain.graph.execution_graph import ExecutionGraph
from generator.domain.graph.execution_node import ExecutionNode
from generator.application.generation.graph.topological_sorter import (
    TopologicalSorter,
)


# ---------------------------------------------------------
# Result
# ---------------------------------------------------------


@dataclass(slots=True)
class CriticalPathResult:
    """
    Result of critical path analysis.
    """

    workflow_duration: float

    critical_path: list[ExecutionNode]

    critical_task_count: int

    max_dependency_depth: int


# ---------------------------------------------------------
# Analyzer
# ---------------------------------------------------------


class CriticalPathAnalyzer:
    """
    Performs Critical Path Analysis.
    """

    def __init__(self) -> None:

        self._sorter = TopologicalSorter()

    # -----------------------------------------------------

    def analyze(
        self,
        graph: ExecutionGraph,
    ) -> CriticalPathResult:
        """
        Analyze workflow critical path.
        """

        ordered = self._sorter.execution_order(graph)

        # --------------------------------------------
        # Forward Pass
        # --------------------------------------------

        for node in ordered:
            if node.is_root:
                node.earliest_start = 0

            else:
                node.earliest_start = max(
                    graph.get_node(parent).earliest_start
                    + graph.get_node(parent).task.estimated_duration_seconds
                    for parent in node.incoming
                )

        workflow_duration = max(
            (node.earliest_start + node.task.estimated_duration_seconds)
            for node in ordered
        )

        # --------------------------------------------
        # Backward Pass
        # --------------------------------------------

        for node in reversed(ordered):
            if node.is_leaf:
                node.latest_start = (
                    workflow_duration - node.task.estimated_duration_seconds
                )

            else:
                node.latest_start = min(
                    graph.get_node(child).latest_start
                    - node.task.estimated_duration_seconds
                    for child in node.outgoing
                )

            node.slack = node.latest_start - node.earliest_start

        critical = [node for node in ordered if abs(node.slack) < 1e-9]

        max_depth = max(
            (node.level for node in ordered),
            default=0,
        )

        return CriticalPathResult(
            workflow_duration=workflow_duration,
            critical_path=critical,
            critical_task_count=len(critical),
            max_dependency_depth=max_depth,
        )

    # -----------------------------------------------------

    def critical_tasks(
        self,
        graph: ExecutionGraph,
    ) -> list[ExecutionNode]:
        """
        Return only critical path tasks.
        """

        return self.analyze(graph).critical_path

    # -----------------------------------------------------

    def workflow_duration(
        self,
        graph: ExecutionGraph,
    ) -> float:
        """
        Return estimated workflow duration.
        """

        return self.analyze(graph).workflow_duration

    # -----------------------------------------------------

    def summary(
        self,
        graph: ExecutionGraph,
    ) -> dict[str, object]:
        """
        Return analysis summary.
        """

        result = self.analyze(graph)

        return {
            "workflow_duration": result.workflow_duration,
            "critical_tasks": result.critical_task_count,
            "critical_path": [node.task.name for node in result.critical_path],
            "max_dependency_depth": result.max_dependency_depth,
        }
