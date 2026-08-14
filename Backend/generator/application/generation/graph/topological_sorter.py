"""
generator/application/generation/graph/topological_sorter.py

Topological Sorter

Produces a valid execution order for an ExecutionGraph.

This implementation uses Kahn's Algorithm.

Responsibilities
----------------
- Produce dependency-safe execution order
- Group nodes into execution levels
- Identify parallel execution opportunities
- Validate graph consistency
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

from generator.domain.graph.execution_graph import ExecutionGraph
from generator.domain.graph.execution_node import ExecutionNode


# ---------------------------------------------------------
# Result
# ---------------------------------------------------------


@dataclass(slots=True)
class TopologicalSortResult:
    """
    Result of topological sorting.
    """

    ordered_nodes: list[ExecutionNode]

    execution_levels: list[list[ExecutionNode]]

    total_levels: int

    parallel_groups: int


# ---------------------------------------------------------
# Sorter
# ---------------------------------------------------------


class TopologicalSorter:
    """
    Produces dependency-safe execution ordering.
    """

    # -----------------------------------------------------

    def sort(
        self,
        graph: ExecutionGraph,
    ) -> TopologicalSortResult:
        """
        Perform Kahn's Topological Sort.
        """

        in_degree = {node.id: len(node.incoming) for node in graph.nodes.values()}

        queue = deque(node for node in graph.nodes.values() if in_degree[node.id] == 0)

        ordered_nodes: list[ExecutionNode] = []

        execution_levels: list[list[ExecutionNode]] = []

        while queue:
            current_level_size = len(queue)

            level_nodes: list[ExecutionNode] = []

            for _ in range(current_level_size):
                node = queue.popleft()

                ordered_nodes.append(node)

                level_nodes.append(node)

                for child_id in node.outgoing:
                    in_degree[child_id] -= 1

                    if in_degree[child_id] == 0:
                        queue.append(graph.get_node(child_id))

            execution_levels.append(level_nodes)

        if len(ordered_nodes) != graph.node_count:
            raise ValueError("Topological sort failed. The graph contains a cycle.")

        # Assign execution levels

        for level, nodes in enumerate(execution_levels):
            for node in nodes:
                node.level = level

                node.execution_group = level

        return TopologicalSortResult(
            ordered_nodes=ordered_nodes,
            execution_levels=execution_levels,
            total_levels=len(execution_levels),
            parallel_groups=len(execution_levels),
        )

    # -----------------------------------------------------

    def execution_order(
        self,
        graph: ExecutionGraph,
    ) -> list[ExecutionNode]:
        """
        Convenience wrapper returning only the ordered nodes.
        """

        return self.sort(graph).ordered_nodes

    # -----------------------------------------------------

    def parallel_groups(
        self,
        graph: ExecutionGraph,
    ) -> list[list[ExecutionNode]]:
        """
        Returns execution levels for parallel scheduling.
        """

        return self.sort(graph).execution_levels

    # -----------------------------------------------------

    def summary(
        self,
        graph: ExecutionGraph,
    ) -> dict[str, object]:
        """
        Generate sorting statistics.
        """

        result = self.sort(graph)

        return {
            "ordered_nodes": len(result.ordered_nodes),
            "execution_levels": result.total_levels,
            "parallel_groups": result.parallel_groups,
            "max_parallelism": max(
                (len(level) for level in result.execution_levels),
                default=0,
            ),
        }
