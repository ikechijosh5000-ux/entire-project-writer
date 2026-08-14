"""
generator/application/generation/graph/parallel_group_builder.py

Parallel Group Builder

Builds parallel execution groups from an ExecutionGraph.

A parallel group contains tasks whose dependencies have all
been satisfied and therefore may execute simultaneously.

The graph MUST already be

- validated
- acyclic
- topologically sortable
"""

from __future__ import annotations

from dataclasses import dataclass

from generator.application.generation.graph.topological_sorter import (
    TopologicalSorter,
)
from generator.domain.graph.execution_graph import ExecutionGraph
from generator.domain.graph.execution_node import ExecutionNode


# ---------------------------------------------------------
# Models
# ---------------------------------------------------------


@dataclass(slots=True)
class ParallelExecutionGroup:
    """
    Represents one parallel execution batch.
    """

    level: int

    nodes: list[ExecutionNode]

    @property
    def size(self) -> int:
        return len(self.nodes)

    @property
    def estimated_duration(self) -> float:
        """
        Parallel batches finish when the slowest
        task completes.
        """

        if not self.nodes:
            return 0.0

        return max(node.task.estimated_duration_seconds for node in self.nodes)


@dataclass(slots=True)
class ParallelExecutionPlan:
    """
    Result returned by the builder.
    """

    groups: list[ParallelExecutionGroup]

    max_parallelism: int

    estimated_duration: float

    total_groups: int


# ---------------------------------------------------------
# Builder
# ---------------------------------------------------------


class ParallelGroupBuilder:
    """
    Builds parallel execution batches.
    """

    def __init__(self) -> None:

        self._sorter = TopologicalSorter()

    # -----------------------------------------------------

    def build(
        self,
        graph: ExecutionGraph,
    ) -> ParallelExecutionPlan:
        """
        Build parallel execution groups.
        """

        result = self._sorter.sort(graph)

        groups: list[ParallelExecutionGroup] = []

        total_duration = 0.0

        max_parallelism = 0

        for level, nodes in enumerate(result.execution_levels):
            group = ParallelExecutionGroup(
                level=level,
                nodes=list(nodes),
            )

            groups.append(group)

            total_duration += group.estimated_duration

            max_parallelism = max(
                max_parallelism,
                group.size,
            )

        return ParallelExecutionPlan(
            groups=groups,
            max_parallelism=max_parallelism,
            estimated_duration=total_duration,
            total_groups=len(groups),
        )

    # -----------------------------------------------------

    def execution_groups(
        self,
        graph: ExecutionGraph,
    ) -> list[ParallelExecutionGroup]:
        """
        Convenience wrapper.
        """

        return self.build(graph).groups

    # -----------------------------------------------------

    def summary(
        self,
        graph: ExecutionGraph,
    ) -> dict:
        """
        Parallel execution statistics.
        """

        plan = self.build(graph)

        return {
            "parallel_groups": plan.total_groups,
            "max_parallelism": plan.max_parallelism,
            "estimated_duration": plan.estimated_duration,
            "group_sizes": [group.size for group in plan.groups],
        }
