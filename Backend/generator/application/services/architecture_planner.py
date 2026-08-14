"""
generator/application/services/architecture_planner.py

Architecture planning service.

Consumes a RequirementsSpecification and produces an ArchitecturePlan.

This service is responsible for selecting architectural patterns,
technologies, project layers, and high-level system organization.

It does NOT generate files.
"""

from __future__ import annotations

from generator.domain.models.architecture import (
    ArchitecturePlan,
    Component,
    Layer,
    Technology,
)
from generator.domain.models.requirements import (
    Feature,
    RequirementsSpecification,
)


class ArchitecturePlanner:
    """
    Produces an ArchitecturePlan from a normalized
    RequirementsSpecification.
    """

    def build(
        self,
        requirements: RequirementsSpecification,
    ) -> ArchitecturePlan:

        architecture = ArchitecturePlan(
            project_name=requirements.project_name,
            description=requirements.summary,
        )

        architecture.layers.extend(self._layers(requirements))

        architecture.components.extend(self._components(requirements))

        architecture.technologies.extend(self._technologies(requirements))

        architecture.dependencies.extend(self._dependencies(requirements))

        architecture.metadata.update(self._metadata(requirements))

        return architecture

    # ---------------------------------------------------------

    def _layers(
        self,
        requirements: RequirementsSpecification,
    ) -> list[Layer]:

        return [
            Layer(name="Presentation"),
            Layer(name="Application"),
            Layer(name="Domain"),
            Layer(name="Infrastructure"),
        ]

    # ---------------------------------------------------------

    def _components(
        self,
        requirements: RequirementsSpecification,
    ) -> list[Component]:

        components = [
            Component(
                name="API",
                description="REST API layer",
            ),
            Component(
                name="Configuration",
                description="Application settings",
            ),
            Component(
                name="Dependency Injection",
                description="Service container",
            ),
        ]

        feature_map = {
            "JWT Authentication": (
                "Authentication",
                "Authentication subsystem",
            ),
            "Redis": (
                "Cache",
                "Caching subsystem",
            ),
            "Background Jobs": (
                "Task Queue",
                "Background processing",
            ),
            "Email": (
                "Email Service",
                "Email delivery",
            ),
        }

        enabled = {feature.name for feature in requirements.features if feature.enabled}

        for feature_name, component in feature_map.items():
            if feature_name in enabled:
                components.append(
                    Component(
                        name=component[0],
                        description=component[1],
                    )
                )

        return components

    # ---------------------------------------------------------

    def _technologies(
        self,
        requirements: RequirementsSpecification,
    ) -> list[Technology]:

        technologies = []

        features = {feature.name for feature in requirements.features}

        if "PostgreSQL" in features:
            technologies.append(
                Technology(
                    name="PostgreSQL",
                    category="Database",
                )
            )

        if "MongoDB" in features:
            technologies.append(
                Technology(
                    name="MongoDB",
                    category="Database",
                )
            )

        if "Redis" in features:
            technologies.append(
                Technology(
                    name="Redis",
                    category="Cache",
                )
            )

        technologies.append(
            Technology(
                name="Python",
                category="Language",
            )
        )

        return technologies

    # ---------------------------------------------------------

    def _dependencies(
        self,
        requirements: RequirementsSpecification,
    ) -> list[str]:

        dependencies = [
            "pydantic",
        ]

        feature_dependencies = {
            "JWT Authentication": "python-jose",
            "Redis": "redis",
            "PostgreSQL": "sqlalchemy",
            "MongoDB": "motor",
            "Background Jobs": "celery",
        }

        enabled = {feature.name for feature in requirements.features}

        for feature_name, dependency in feature_dependencies.items():
            if feature_name in enabled:
                dependencies.append(dependency)

        return dependencies

    # ---------------------------------------------------------

    def _metadata(
        self,
        requirements: RequirementsSpecification,
    ) -> dict[str, str]:

        return {
            "planner": "ArchitecturePlanner",
            "complexity": requirements.complexity.value,
        }
