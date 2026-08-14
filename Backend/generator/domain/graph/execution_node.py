"""
generator/domain/graph/execution_node.py

Execution Node

Represents a node within the execution graph.

The node wraps a GenerationTask and stores graph-related
information used by dependency analysis, scheduling,
critical-path analysis and parallel execution.

ExecutionNode contains no execution logic.
"""

from __future__ import annotations

from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field

from generator.domain.models.generation_task import GenerationTask


class ExecutionNode(BaseModel):
    """
    Represents a node in the execution graph.
    """

    model_config = ConfigDict(
        validate_assignment=True,
        extra="forbid",
    )

    # ---------------------------------------------------------
    # Identity
    # ---------------------------------------------------------

    id: str = Field(default_factory=lambda: str(uuid4()))

    task: GenerationTask

    # ---------------------------------------------------------
    # Graph Relationships
    # ---------------------------------------------------------

    incoming: set[str] = Field(default_factory=set)

    outgoing: set[str] = Field(default_factory=set)

    # ---------------------------------------------------------
    # Analysis
    # ---------------------------------------------------------

    level: int = 0

    dependency_depth: int = 0

    critical_path_length: int = 0

    execution_group: int = 0

    # ---------------------------------------------------------
    # Scheduling
    # ---------------------------------------------------------

    priority_score: float = 0.0

    earliest_start: float = 0.0

    latest_start: float = 0.0

    slack: float = 0.0

    # ---------------------------------------------------------
    # Metadata
    # ---------------------------------------------------------

    metadata: dict[str, str] = Field(default_factory=dict)

    # ---------------------------------------------------------
    # Properties
    # ---------------------------------------------------------

    @property
    def task_id(self) -> str:
        return self.task.id

    @property
    def file_path(self) -> str:
        return self.task.file_path

    @property
    def has_dependencies(self) -> bool:
        return bool(self.incoming)

    @property
    def has_dependents(self) -> bool:
        return bool(self.outgoing)

    @property
    def dependency_count(self) -> int:
        return len(self.incoming)

    @property
    def dependent_count(self) -> int:
        return len(self.outgoing)

    @property
    def is_root(self) -> bool:
        """
        Root nodes have no incoming edges.
        """

        return not self.incoming

    @property
    def is_leaf(self) -> bool:
        """
        Leaf nodes have no outgoing edges.
        """

        return not self.outgoing

    @property
    def is_critical(self) -> bool:
        """
        Critical path nodes have zero slack.
        """

        return self.slack == 0

    # ---------------------------------------------------------
    # Graph Operations
    # ---------------------------------------------------------

    def add_incoming(self, node_id: str) -> None:
        self.incoming.add(node_id)

    def add_outgoing(self, node_id: str) -> None:
        self.outgoing.add(node_id)

    def remove_incoming(self, node_id: str) -> None:
        self.incoming.discard(node_id)

    def remove_outgoing(self, node_id: str) -> None:
        self.outgoing.discard(node_id)

    # ---------------------------------------------------------

    def summary(self) -> dict[str, object]:
        """
        Lightweight node summary.
        """

        return {
            "id": self.id,
            "task_id": self.task.id,
            "task": self.task.name,
            "priority": self.priority_score,
            "level": self.level,
            "dependency_depth": self.dependency_depth,
            "incoming": len(self.incoming),
            "outgoing": len(self.outgoing),
            "critical": self.is_critical,
        }
