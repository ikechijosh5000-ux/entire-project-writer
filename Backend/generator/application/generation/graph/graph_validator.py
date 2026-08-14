"""
generator/application/generation/graph/graph_validator.py

Graph Validator

Performs complete structural validation of an ExecutionGraph.

Responsibilities
----------------
- Validate graph integrity
- Validate node references
- Validate edge references
- Detect cycles
- Detect orphaned nodes
- Detect duplicate dependencies
- Validate graph connectivity
- Produce detailed validation results

This validator is the single entry point for graph validation.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from generator.application.generation.graph.cycle_detector import (
    CycleDetector,
)
from generator.domain.graph.execution_graph import ExecutionGraph


# ---------------------------------------------------------
# Validation Models
# ---------------------------------------------------------


@dataclass(slots=True)
class ValidationIssue:
    """
    Represents a validation problem.
    """

    code: str

    message: str

    severity: str = "ERROR"


@dataclass(slots=True)
class GraphValidationResult:
    """
    Result returned by GraphValidator.
    """

    valid: bool

    issues: list[ValidationIssue] = field(default_factory=list)

    warnings: list[ValidationIssue] = field(default_factory=list)

    def add_error(
        self,
        code: str,
        message: str,
    ) -> None:

        self.issues.append(
            ValidationIssue(
                code=code,
                message=message,
                severity="ERROR",
            )
        )

    def add_warning(
        self,
        code: str,
        message: str,
    ) -> None:

        self.warnings.append(
            ValidationIssue(
                code=code,
                message=message,
                severity="WARNING",
            )
        )


# ---------------------------------------------------------
# Validator
# ---------------------------------------------------------


class GraphValidator:
    """
    Performs complete graph validation.
    """

    def __init__(self) -> None:

        self._cycle_detector = CycleDetector()

    # -----------------------------------------------------

    def validate(
        self,
        graph: ExecutionGraph,
    ) -> GraphValidationResult:

        result = GraphValidationResult(valid=True)

        self._validate_nodes(
            graph,
            result,
        )

        self._validate_edges(
            graph,
            result,
        )

        self._validate_cycles(
            graph,
            result,
        )

        self._validate_roots(
            graph,
            result,
        )

        self._validate_isolated_nodes(
            graph,
            result,
        )

        result.valid = len(result.issues) == 0

        return result

    # -----------------------------------------------------

    def raise_if_invalid(
        self,
        graph: ExecutionGraph,
    ) -> None:

        result = self.validate(graph)

        if result.valid:
            return

        message = "\n".join(f"[{i.code}] {i.message}" for i in result.issues)

        raise ValueError(f"Execution graph validation failed:\n{message}")

    # -----------------------------------------------------
    # Individual Validators
    # -----------------------------------------------------

    def _validate_nodes(
        self,
        graph: ExecutionGraph,
        result: GraphValidationResult,
    ) -> None:

        for node in graph.nodes.values():
            if node.task is None:
                result.add_error(
                    "NODE001",
                    f"Node {node.id} has no task.",
                )

    # -----------------------------------------------------

    def _validate_edges(
        self,
        graph: ExecutionGraph,
        result: GraphValidationResult,
    ) -> None:

        seen: set[tuple[str, str]] = set()

        for edge in graph.edges.values():
            if edge.source not in graph.nodes:
                result.add_error(
                    "EDGE001",
                    f"Unknown source node {edge.source}",
                )

            if edge.target not in graph.nodes:
                result.add_error(
                    "EDGE002",
                    f"Unknown target node {edge.target}",
                )

            key = (edge.source, edge.target)

            if key in seen:
                result.add_error(
                    "EDGE003",
                    f"Duplicate edge {edge.source} -> {edge.target}",
                )

            seen.add(key)

    # -----------------------------------------------------

    def _validate_cycles(
        self,
        graph: ExecutionGraph,
        result: GraphValidationResult,
    ) -> None:

        cycle = self._cycle_detector.detect(graph)

        if cycle.has_cycle:
            result.add_error(
                "GRAPH001",
                "Circular dependency detected: " + " -> ".join(cycle.cycle),
            )

    # -----------------------------------------------------

    def _validate_roots(
        self,
        graph: ExecutionGraph,
        result: GraphValidationResult,
    ) -> None:

        if graph.root_count == 0:
            result.add_error(
                "GRAPH002",
                "Graph contains no root node.",
            )

    # -----------------------------------------------------

    def _validate_isolated_nodes(
        self,
        graph: ExecutionGraph,
        result: GraphValidationResult,
    ) -> None:

        for node in graph.nodes.values():
            if not node.incoming and not node.outgoing and graph.node_count > 1:
                result.add_warning(
                    "GRAPH003",
                    f"Node '{node.task.name}' is isolated.",
                )

    # -----------------------------------------------------

    def summary(
        self,
        graph: ExecutionGraph,
    ) -> dict:

        result = self.validate(graph)

        return {
            "valid": result.valid,
            "errors": len(result.issues),
            "warnings": len(result.warnings),
        }
