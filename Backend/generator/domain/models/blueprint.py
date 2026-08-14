"""
generator/domain/models/blueprint.py

Defines the complete project blueprint.

The blueprint is the canonical representation of the project that will
be generated.

Nothing is written to disk directly from the ArchitecturePlan.

Instead:

ArchitecturePlan
        │
        ▼
ProjectBlueprint
        │
        ▼
GenerationPlan
        │
        ▼
Generated Files
"""

from __future__ import annotations

from enum import StrEnum
from pathlib import PurePosixPath

from pydantic import BaseModel, ConfigDict, Field


# ============================================================
# ENUMS
# ============================================================


class NodeType(StrEnum):
    DIRECTORY = "directory"
    PACKAGE = "package"
    MODULE = "module"
    FILE = "file"


# ============================================================
# DIRECTORY
# ============================================================


class DirectoryNode(BaseModel):
    model_config = ConfigDict(frozen=True)

    path: PurePosixPath

    description: str = ""


# ============================================================
# PYTHON PACKAGE
# ============================================================


class PackageNode(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: str

    path: PurePosixPath

    description: str = ""


# ============================================================
# MODULE
# ============================================================


class ModuleNode(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: str

    package: str

    description: str

    dependencies: list[str] = Field(default_factory=list)


# ============================================================
# FILE
# ============================================================


class FileNode(BaseModel):
    model_config = ConfigDict(frozen=True)

    path: PurePosixPath

    module: str

    description: str

    template: str | None = None

    generated: bool = False


# ============================================================
# IMPORT RELATIONSHIP
# ============================================================


class ImportRelationship(BaseModel):
    model_config = ConfigDict(frozen=True)

    source: str

    target: str


# ============================================================
# GENERATION STEP
# ============================================================


class GenerationStep(BaseModel):
    model_config = ConfigDict(frozen=True)

    order: int

    file: PurePosixPath

    depends_on: list[PurePosixPath] = Field(
        default_factory=list,
    )


# ============================================================
# BLUEPRINT
# ============================================================


class ProjectBlueprint(BaseModel):
    """
    Complete project blueprint.

    This is the single source of truth describing every object that
    should exist in the generated project.
    """

    model_config = ConfigDict(
        validate_assignment=True,
    )

    name: str

    version: str = "1.0"

    directories: list[DirectoryNode] = Field(
        default_factory=list,
    )

    packages: list[PackageNode] = Field(
        default_factory=list,
    )

    modules: list[ModuleNode] = Field(
        default_factory=list,
    )

    files: list[FileNode] = Field(
        default_factory=list,
    )

    imports: list[ImportRelationship] = Field(
        default_factory=list,
    )

    generation_steps: list[GenerationStep] = Field(
        default_factory=list,
    )

    metadata: dict[str, str] = Field(
        default_factory=dict,
    )

    # --------------------------------------------------------

    def add_directory(
        self,
        directory: DirectoryNode,
    ) -> None:

        self.directories.append(directory)

    def add_package(
        self,
        package: PackageNode,
    ) -> None:

        self.packages.append(package)

    def add_module(
        self,
        module: ModuleNode,
    ) -> None:

        self.modules.append(module)

    def add_file(
        self,
        file: FileNode,
    ) -> None:

        self.files.append(file)

    def ordered_generation_steps(
        self,
    ) -> list[GenerationStep]:

        return sorted(
            self.generation_steps,
            key=lambda step: step.order,
        )

    @property
    def total_files(self) -> int:

        return len(self.files)

    @property
    def total_packages(self) -> int:

        return len(self.packages)

    @property
    def total_modules(self) -> int:

        return len(self.modules)
