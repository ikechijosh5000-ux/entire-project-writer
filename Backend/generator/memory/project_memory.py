"""
generator/memory/project_memory.py

Central project memory used by every phase of the generation pipeline.

The ProjectMemory object acts as the single source of truth shared by:

- Requirements Planner
- Architecture Planner
- Blueprint Generator
- File Generator
- Code Reviewer
- Repair Agent
- Validator

Nothing should be generated without consulting ProjectMemory.
"""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from generator.models.file import GeneratedFile
from generator.models.project import Project


class ProjectMemory(BaseModel):
    """
    Shared project memory.

    Every stage of the pipeline both reads from and writes to this object.
    """

    model_config = ConfigDict(
        validate_assignment=True,
        arbitrary_types_allowed=True,
    )

    # ==========================================================
    # PROJECT
    # ==========================================================

    project: Project

    # ==========================================================
    # USER REQUEST
    # ==========================================================

    original_request: str

    normalized_request: str = ""

    # ==========================================================
    # ARCHITECTURE
    # ==========================================================

    architecture: dict[str, Any] = Field(default_factory=dict)

    blueprint: dict[str, Any] = Field(default_factory=dict)

    api_design: dict[str, Any] = Field(default_factory=dict)

    database_schema: dict[str, Any] = Field(default_factory=dict)

    # ==========================================================
    # GENERATED FILES
    # ==========================================================

    generated_files: dict[str, GeneratedFile] = Field(default_factory=dict)

    # ==========================================================
    # IMPORT INDEX
    # ==========================================================

    imports: dict[str, list[str]] = Field(default_factory=dict)

    # ==========================================================
    # SYMBOL INDEX
    # ==========================================================

    classes: dict[str, str] = Field(default_factory=dict)

    functions: dict[str, str] = Field(default_factory=dict)

    variables: dict[str, str] = Field(default_factory=dict)

    # ==========================================================
    # DEPENDENCIES
    # ==========================================================

    dependencies: set[str] = Field(default_factory=set)

    # ==========================================================
    # ENVIRONMENT
    # ==========================================================

    environment_variables: dict[str, str] = Field(default_factory=dict)

    # ==========================================================
    # REVIEW
    # ==========================================================

    review_notes: list[str] = Field(default_factory=list)

    # ==========================================================
    # REPAIR HISTORY
    # ==========================================================

    repair_history: list[str] = Field(default_factory=list)

    # ==========================================================
    # VALIDATION
    # ==========================================================

    validation_results: dict[str, bool] = Field(default_factory=dict)

    # ==========================================================
    # METADATA
    # ==========================================================

    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    metadata: dict[str, Any] = Field(default_factory=dict)

    # ==========================================================
    # FILE OPERATIONS
    # ==========================================================

    def add_file(
        self,
        file: GeneratedFile,
    ) -> None:
        """
        Register a generated file.
        """

        key = str(file.path)

        self.generated_files[key] = file

        self.project.add_file(file)

    def get_file(
        self,
        path: str | Path,
    ) -> GeneratedFile | None:
        """
        Retrieve a generated file.
        """

        return self.generated_files.get(str(path))

    def file_exists(
        self,
        path: str | Path,
    ) -> bool:
        """
        Check if a file exists in memory.
        """

        return str(path) in self.generated_files

    # ==========================================================
    # DEPENDENCIES
    # ==========================================================

    def add_dependency(
        self,
        dependency: str,
    ) -> None:
        """
        Register a dependency.
        """

        self.dependencies.add(dependency)

        self.project.add_dependency(dependency)

    # ==========================================================
    # SYMBOLS
    # ==========================================================

    def register_class(
        self,
        name: str,
        file_path: str,
    ) -> None:
        """
        Register a class.
        """

        self.classes[name] = file_path

    def register_function(
        self,
        name: str,
        file_path: str,
    ) -> None:
        """
        Register a function.
        """

        self.functions[name] = file_path

    def register_variable(
        self,
        name: str,
        file_path: str,
    ) -> None:
        """
        Register a variable.
        """

        self.variables[name] = file_path

    # ==========================================================
    # IMPORTS
    # ==========================================================

    def register_import(
        self,
        file_path: str,
        import_name: str,
    ) -> None:
        """
        Register an import used by a file.
        """

        self.imports.setdefault(file_path, [])

        if import_name not in self.imports[file_path]:
            self.imports[file_path].append(import_name)

    # ==========================================================
    # REVIEW
    # ==========================================================

    def add_review(
        self,
        note: str,
    ) -> None:
        """
        Store review feedback.
        """

        self.review_notes.append(note)

    # ==========================================================
    # REPAIR
    # ==========================================================

    def add_repair(
        self,
        note: str,
    ) -> None:
        """
        Store repair history.
        """

        self.repair_history.append(note)

    # ==========================================================
    # VALIDATION
    # ==========================================================

    def set_validation(
        self,
        validator: str,
        passed: bool,
    ) -> None:
        """
        Record validation results.
        """

        self.validation_results[validator] = passed

    # ==========================================================
    # CONTEXT
    # ==========================================================

    def build_generation_context(
        self,
    ) -> dict[str, Any]:
        """
        Build a compact context object suitable for LLM prompts.
        """

        return {
            "project": self.project.model_dump(),
            "architecture": self.architecture,
            "blueprint": self.blueprint,
            "api_design": self.api_design,
            "database_schema": self.database_schema,
            "dependencies": sorted(self.dependencies),
            "classes": self.classes,
            "functions": self.functions,
            "environment_variables": self.environment_variables,
        }
