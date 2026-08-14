"""
generator/domain/models/dependency.py

Project dependency graph.

The DependencyGraph models relationships between project components.

It is used by:

- Blueprint Builder
- Generation Planner
- Context Builder
- Reviewer
- Validator
- Repair Engine

This graph MUST remain acyclic.
"""

from __future__ import annotations

from collections import defaultdict, deque
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


# ============================================================
# ENUMS
# ============================================================


class DependencyType(StrEnum):
    IMPORT = "import"
    SERVICE = "service"
    DATABASE = "database"
    CONFIGURATION = "configuration"
    MIDDLEWARE = "middleware"
    EXTERNAL = "external"


# ============================================================
# NODE
# ============================================================


class DependencyNode(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str

    name: str

    category: str

    description: str = ""


# ============================================================
# EDGE
# ============================================================


class DependencyEdge(BaseModel):
    model_config = ConfigDict(frozen=True)

    source: str

    target: str

    dependency_type: DependencyType

    required: bool = True


# ============================================================
# GRAPH
# ============================================================


class DependencyGraph(BaseModel):
    """
    Directed dependency graph.
    """

    model_config = ConfigDict(
        validate_assignment=True,
    )

    nodes: dict[str, DependencyNode] = Field(
        default_factory=dict,
    )

    edges: list[DependencyEdge] = Field(
        default_factory=list,
    )

    # --------------------------------------------------------

    def add_node(
        self,
        node: DependencyNode,
    ) -> None:

        self.nodes[node.id] = node

    # --------------------------------------------------------

    def add_edge(
        self,
        edge: DependencyEdge,
    ) -> None:

        if edge.source not in self.nodes:
            raise ValueError(f"Unknown node: {edge.source}")

        if edge.target not in self.nodes:
            raise ValueError(f"Unknown node: {edge.target}")

        self.edges.append(edge)

    # --------------------------------------------------------

    def dependencies_of(
        self,
        node_id: str,
    ) -> list[str]:

        return [edge.target for edge in self.edges if edge.source == node_id]

    # --------------------------------------------------------

    def dependents_of(
        self,
        node_id: str,
    ) -> list[str]:

        return [edge.source for edge in self.edges if edge.target == node_id]

    # --------------------------------------------------------

    def topological_sort(
        self,
    ) -> list[str]:
        """
        Returns dependency-safe generation order.

        Raises
        ------
        ValueError
            If a circular dependency exists.
        """

        graph = defaultdict(list)

        indegree = defaultdict(int)

        for node in self.nodes:
            indegree[node] = 0

        for edge in self.edges:
            graph[edge.target].append(edge.source)

            indegree[edge.source] += 1

        queue = deque()

        for node in indegree:
            if indegree[node] == 0:
                queue.append(node)

        result = []

        while queue:
            current = queue.popleft()

            result.append(current)

            for neighbor in graph[current]:
                indegree[neighbor] -= 1

                if indegree[neighbor] == 0:
                    queue.append(neighbor)

        if len(result) != len(self.nodes):
            raise ValueError("Circular dependency detected.")

        return result

    # --------------------------------------------------------

    def has_cycles(
        self,
    ) -> bool:

        try:
            self.topological_sort()

            return False

        except ValueError:
            return True

    # --------------------------------------------------------

    @property
    def total_nodes(
        self,
    ) -> int:

        return len(self.nodes)

    @property
    def total_edges(
        self,
    ) -> int:

        return len(self.edges)
