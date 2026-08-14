"""
generator/application/blueprint/blueprint_builder.py

Blueprint Builder.

Converts an ArchitecturePlan into a complete ProjectBlueprint.

This service coordinates specialized builders responsible for creating
directories, packages, modules, files, and relationships.

It does NOT generate source code.
"""

from __future__ import annotations

from generator.application.blueprint.directory_builder import DirectoryBuilder
from generator.application.blueprint.file_builder import FileBuilder
from generator.application.blueprint.module_builder import ModuleBuilder
from generator.application.blueprint.package_builder import PackageBuilder
from generator.application.blueprint.relationship_builder import (
    RelationshipBuilder,
)

from generator.domain.models.architecture import ArchitecturePlan
from generator.domain.models.blueprint import ProjectBlueprint


class BlueprintBuilder:
    """
    Coordinates construction of the ProjectBlueprint.
    """

    def __init__(
        self,
        directory_builder: DirectoryBuilder,
        package_builder: PackageBuilder,
        module_builder: ModuleBuilder,
        file_builder: FileBuilder,
        relationship_builder: RelationshipBuilder,
    ) -> None:

        self._directories = directory_builder
        self._packages = package_builder
        self._modules = module_builder
        self._files = file_builder
        self._relationships = relationship_builder

    # --------------------------------------------------------

    def build(
        self,
        architecture: ArchitecturePlan,
    ) -> ProjectBlueprint:

        blueprint = ProjectBlueprint(
            name=architecture.project_name,
        )

        self._directories.build(
            architecture,
            blueprint,
        )

        self._packages.build(
            architecture,
            blueprint,
        )

        self._modules.build(
            architecture,
            blueprint,
        )

        self._files.build(
            architecture,
            blueprint,
        )

        self._relationships.build(
            architecture,
            blueprint,
        )

        return blueprint
