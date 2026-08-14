"""
generator/domain/models/context.py

Generation context.

A GenerationContext is the ONLY information provided to the LLM when
generating a file.

Its purpose is to minimize token usage while maximizing consistency.

GenerationContext is built by the ContextBuilder service from:

- ArchitecturePlan
- ProjectBlueprint
- DependencyGraph
- GenerationPlan
- ProjectMemory

The LLM should never receive the entire project memory directly.
"""

from __future__ import annotations

from pathlib import PurePosixPath

from pydantic import BaseModel, ConfigDict, Field

from generator.domain.models.architecture import ArchitecturePlan
from generator.domain.models.blueprint import FileNode
from generator.domain.models.dependency import DependencyNode


# ============================================================
# IMPORT CONTEXT
# ============================================================


class ImportContext(BaseModel):
    model_config = ConfigDict(frozen=True)

    imports: list[str] = Field(default_factory=list)


# ============================================================
# RELATED FILE
# ============================================================


class RelatedFile(BaseModel):
    model_config = ConfigDict(frozen=True)

    path: PurePosixPath

    summary: str

    exists: bool = True


# ============================================================
# SYMBOL
# ============================================================


class SymbolContext(BaseModel):
    model_config = ConfigDict(frozen=True)

    classes: list[str] = Field(default_factory=list)

    functions: list[str] = Field(default_factory=list)

    constants: list[str] = Field(default_factory=list)


# ============================================================
# FILE CONTEXT
# ============================================================


class FileContext(BaseModel):
    model_config = ConfigDict(frozen=True)

    file: FileNode

    description: str

    package: str

    module: str


# ============================================================
# GENERATION CONTEXT
# ============================================================


class GenerationContext(BaseModel):
    """
    Complete context required to generate one file.
    """

    model_config = ConfigDict(
        validate_assignment=True,
    )

    architecture: ArchitecturePlan

    target_file: FileContext

    related_files: list[RelatedFile] = Field(
        default_factory=list,
    )

    dependency_nodes: list[DependencyNode] = Field(
        default_factory=list,
    )

    imports: ImportContext = Field(
        default_factory=ImportContext,
    )

    symbols: SymbolContext = Field(
        default_factory=SymbolContext,
    )

    environment_variables: list[str] = Field(
        default_factory=list,
    )

    coding_rules: list[str] = Field(
        default_factory=list,
    )

    project_constraints: list[str] = Field(
        default_factory=list,
    )

    prompt_variables: dict[str, str] = Field(
        default_factory=dict,
    )

    metadata: dict[str, str] = Field(
        default_factory=dict,
    )

    # -------------------------------------------------------

    @property
    def related_file_count(
        self,
    ) -> int:

        return len(self.related_files)

    @property
    def dependency_count(
        self,
    ) -> int:

        return len(self.dependency_nodes)

    @property
    def import_count(
        self,
    ) -> int:

        return len(self.imports.imports)
