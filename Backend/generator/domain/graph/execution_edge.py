"""
generator/domain/graph/execution_edge.py

Execution Edge

Represents a directed dependency between two ExecutionNodes.

The graph is a Directed Acyclic Graph (DAG).

    source ─────► target

Meaning:

The target node cannot execute until the source node
has successfully completed.
"""

from __future__ import annotations

from enum import StrEnum
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field


# ---------------------------------------------------------
# Edge Types
# ---------------------------------------------------------


class EdgeType(StrEnum):
    """
    Types of dependency relationships.
    """

    REQUIRED = "required"

    OPTIONAL = "optional"

    REVIEW = "review"

    REPAIR = "repair"

    VALIDATION = "validation"

    GENERATED_FROM = "generated_from"


# ---------------------------------------------------------
# Execution Edge
# ---------------------------------------------------------


class ExecutionEdge(BaseModel):
    """
    Represents a directed edge in the execution graph.
    """

    model_config = ConfigDict(
        validate_assignment=True,
        extra="forbid",
    )

    id: str = Field(default_factory=lambda: str(uuid4()))

    source: str = Field(..., description="Source node ID.")

    target: str = Field(..., description="Target node ID.")

    edge_type: EdgeType = Field(default=EdgeType.REQUIRED)

    weight: float = Field(default=1.0, ge=0, description="Relative scheduling weight.")

    description: str | None = None

    metadata: dict[str, str] = Field(default_factory=dict)

    # -----------------------------------------------------

    @property
    def is_required(self) -> bool:
        return self.edge_type is EdgeType.REQUIRED

    @property
    def is_optional(self) -> bool:
        return self.edge_type is EdgeType.OPTIONAL

    @property
    def is_review(self) -> bool:
        return self.edge_type is EdgeType.REVIEW

    @property
    def is_validation(self) -> bool:
        return self.edge_type is EdgeType.VALIDATION

    @property
    def is_repair(self) -> bool:
        return self.edge_type is EdgeType.REPAIR

    # -----------------------------------------------------

    def summary(self) -> dict[str, object]:
        """
        Lightweight representation.
        """

        return {
            "id": self.id,
            "source": self.source,
            "target": self.target,
            "type": self.edge_type,
            "weight": self.weight,
        }
