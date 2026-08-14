"""
generator/domain/graph/execution_graph.py

Execution Graph

Represents the complete Directed Acyclic Graph (DAG) for the
Generation Engine.

The graph stores ExecutionNodes and ExecutionEdges and provides
high-level graph operations.

Responsibilities
----------------
- Store nodes and edges
- Maintain graph consistency
- Provide fast graph lookups
- Query dependencies
- Query dependents
- Support graph traversal
- Support graph analysis
- Support scheduling

Execution algorithms such as cycle detection, topological sorting,
and critical path analysis are intentionally implemented in
dedicated services.
"""

from __future__ import annotations

from collections import defaultdict
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field

from generator.domain.graph.execution_edge import ExecutionEdge
from generator.domain.graph.execution_node import ExecutionNode


class ExecutionGraph(BaseModel):
    """
    Root graph object representing the complete execution DAG.
    """

    model_config = ConfigDict(
        validate_assignment=True,
        extra="forbid",
    )

    id: str = Field(default_factory=lambda: str(uuid4()))

    name: str = "Execution Graph"

    nodes: dict[str, ExecutionNode] = Field(default_factory=dict)

    edges: dict[str, ExecutionEdge] = Field(default_factory=dict)

    metadata: dict[str, str] = Field(default_factory=dict)

    # ---------------------------------------------------------
    # Node Operations
    # ---------------------------------------------------------

    def add_node(
        self,
        node: ExecutionNode,
    ) -> None:
        """
        Add a node to the graph.
        """
        self.nodes[node.id] = node

    def remove_node(
        self,
        node_id: str,
    ) -> None:
        """
        Remove a node and all connected edges.
        """

        if node_id not in self.nodes:
            return

        edge_ids = [
            edge.id
            for edge in self.edges.values()
            if edge.source == node_id or edge.target == node_id
        ]

        for edge_id in edge_ids:
            self.remove_edge(edge_id)

        del self.nodes[node_id]

    def get_node(
        self,
        node_id: str,
    ) -> ExecutionNode | None:
        """
        Retrieve a node by ID.
        """

        return self.nodes.get(node_id)

    # ---------------------------------------------------------
    # Edge Operations
    # ---------------------------------------------------------

    def add_edge(
        self,
        edge: ExecutionEdge,
    ) -> None:
        """
        Add a directed edge.
        """

        if edge.source not in self.nodes:
            raise KeyError(f"Unknown node: {edge.source}")

        if edge.target not in self.nodes:
            raise KeyError(f"Unknown node: {edge.target}")

        self.edges[edge.id] = edge

        self.nodes[edge.source].add_outgoing(edge.target)

        self.nodes[edge.target].add_incoming(edge.source)

    def remove_edge(
        self,
        edge_id: str,
    ) -> None:
        """
        Remove an edge.
        """

        edge = self.edges.get(edge_id)

        if edge is None:
            return

        self.nodes[edge.source].remove_outgoing(edge.target)

        self.nodes[edge.target].remove_incoming(edge.source)

        del self.edges[edge_id]

    # ---------------------------------------------------------
    # Graph Queries
    # ---------------------------------------------------------

    def roots(self) -> list[ExecutionNode]:
        """
        Nodes without dependencies.
        """

        return [node for node in self.nodes.values() if node.is_root]

    def leaves(self) -> list[ExecutionNode]:
        """
        Nodes without dependents.
        """

        return [node for node in self.nodes.values() if node.is_leaf]

    def dependencies(
        self,
        node_id: str,
    ) -> list[ExecutionNode]:
        """
        Immediate dependency nodes.
        """

        node = self.nodes[node_id]

        return [self.nodes[parent] for parent in node.incoming]

    def dependents(
        self,
        node_id: str,
    ) -> list[ExecutionNode]:
        """
        Immediate dependent nodes.
        """

        node = self.nodes[node_id]

        return [self.nodes[child] for child in node.outgoing]

    # ---------------------------------------------------------
    # Graph Statistics
    # ---------------------------------------------------------

    @property
    def node_count(self) -> int:
        return len(self.nodes)

    @property
    def edge_count(self) -> int:
        return len(self.edges)

    @property
    def root_count(self) -> int:
        return len(self.roots())

    @property
    def leaf_count(self) -> int:
        return len(self.leaves())

    @property
    def adjacency_list(self) -> dict[str, list[str]]:
        """
        Standard adjacency list representation.
        """

        graph = defaultdict(list)

        for edge in self.edges.values():
            graph[edge.source].append(edge.target)

        return dict(graph)

    # ---------------------------------------------------------
    # Utility
    # ---------------------------------------------------------

    def clear(self) -> None:
        """
        Remove all nodes and edges.
        """

        self.nodes.clear()
        self.edges.clear()

    def summary(self) -> dict[str, object]:
        """
        Graph summary for logging and metrics.
        """

        return {
            "graph_id": self.id,
            "name": self.name,
            "nodes": self.node_count,
            "edges": self.edge_count,
            "roots": self.root_count,
            "leaves": self.leaf_count,
        }
