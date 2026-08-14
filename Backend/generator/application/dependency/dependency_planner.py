"""
generator/application/dependency/dependency_planner.py

Dependency planning service.

Consumes a ProjectBlueprint and produces a DependencyGraph.

Responsible for discovering relationships between blueprint nodes,
validating dependency integrity, detecting cycles, and computing a
deterministic generation order.
"""

from __future__ import annotations

from generator.application.dependency.cycle_detector import CycleDetector
from generator.application.dependency.dependency_scanner import DependencyScanner
from generator.application.dependency.dependency_validator import DependencyValidator
from generator.application.dependency.graph_builder import GraphBuilder
from generator.application.dependency.topological_sorter import TopologicalSorter

from generator.domain.models.blueprint import ProjectBlueprint
from generator.domain.models.dependency_graph import DependencyGraph


class DependencyPlanner:
    def __init__(
        self,
        scanner: DependencyScanner,
        graph_builder: GraphBuilder,
        validator: DependencyValidator,
        cycle_detector: CycleDetector,
        sorter: TopologicalSorter,
    ) -> None:

        self._scanner = scanner
        self._graph_builder = graph_builder
        self._validator = validator
        self._cycle_detector = cycle_detector
        self._sorter = sorter

    # ----------------------------------------------------------

    def build(
        self,
        blueprint: ProjectBlueprint,
    ) -> DependencyGraph:

        discovered = self._scanner.scan(blueprint)

        graph = self._graph_builder.build(discovered)

        self._validator.validate(graph)

        self._cycle_detector.validate(graph)

        graph.generation_order = self._sorter.sort(graph)

        return graph
