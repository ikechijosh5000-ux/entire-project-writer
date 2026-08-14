"""
generator/application/generation/graph/cycle_detector.py

Cycle Detector

Detects circular dependencies in an ExecutionGraph.

The execution graph MUST remain a Directed Acyclic Graph (DAG).

This implementation uses Depth-First Search (DFS) with a recursion
stack to identify dependency cycles.

Responsibilities
----------------
- Detect dependency cycles
- Return the offending cycle path
- Validate DAG integrity
- Support graph validation
"""

from __future__ import annotations

from dataclasses import dataclass

from generator.domain.graph.execution_graph import ExecutionGraph


# ---------------------------------------------------------
# Result
# ---------------------------------------------------------


@dataclass(slots=True)
class CycleDetectionResult:
    """
    Result of cycle detection.
    """

    has_cycle: bool

    cycle: list[str]


# ---------------------------------------------------------
# Detector
# ---------------------------------------------------------


class CycleDetector:
    """
    Detect cycles inside an ExecutionGraph.
    """

    # -----------------------------------------------------

    def detect(
        self,
        graph: ExecutionGraph,
    ) -> CycleDetectionResult:
        """
        Detect whether the graph contains a cycle.
        """

        visited: set[str] = set()

        recursion_stack: set[str] = set()

        path: list[str] = []

        for node_id in graph.nodes:
            if node_id not in visited:
                cycle = self._dfs(
                    graph,
                    node_id,
                    visited,
                    recursion_stack,
                    path,
                )

                if cycle:
                    return CycleDetectionResult(
                        has_cycle=True,
                        cycle=cycle,
                    )

        return CycleDetectionResult(
            has_cycle=False,
            cycle=[],
        )

    # -----------------------------------------------------

    def validate(
        self,
        graph: ExecutionGraph,
    ) -> None:
        """
        Raise an exception if a cycle exists.
        """

        result = self.detect(graph)

        if result.has_cycle:
            cycle = " -> ".join(result.cycle)

            raise ValueError(f"Circular dependency detected: {cycle}")

    # -----------------------------------------------------

    def _dfs(
        self,
        graph: ExecutionGraph,
        node_id: str,
        visited: set[str],
        recursion_stack: set[str],
        path: list[str],
    ) -> list[str]:

        visited.add(node_id)

        recursion_stack.add(node_id)

        path.append(node_id)

        node = graph.get_node(node_id)

        if node is None:
            return []

        for child in node.outgoing:
            if child not in visited:
                cycle = self._dfs(
                    graph,
                    child,
                    visited,
                    recursion_stack,
                    path,
                )

                if cycle:
                    return cycle

            elif child in recursion_stack:
                start = path.index(child)

                return path[start:] + [child]

        recursion_stack.remove(node_id)

        path.pop()

        return []

    # -----------------------------------------------------

    def is_dag(
        self,
        graph: ExecutionGraph,
    ) -> bool:
        """
        Returns True if the graph is acyclic.
        """

        return not self.detect(graph).has_cycle
