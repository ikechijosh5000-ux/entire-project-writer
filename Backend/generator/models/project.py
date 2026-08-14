"""
generator/models/project.py

Defines the Project model used throughout the generation pipeline.

The Project object is the central representation of the generated project.
It contains metadata, project-wide state, generated files, dependencies,
environment variables, and high-level progress information.

This model intentionally avoids becoming a "God Object". More specialized
objects (Blueprint, ReviewReport, ValidationReport, etc.) will be added in
later phases.
"""

from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

from generator.models.file import GeneratedFile


# =============================================================================
# ENUMS
# =============================================================================


class ProjectStatus(StrEnum):
    """
    Overall project lifecycle.
    """

    CREATED = "created"

    PLANNING = "planning"

    GENERATING = "generating"

    REVIEWING = "reviewing"

    REPAIRING = "repairing"

    VALIDATING = "validating"

    COMPLETED = "completed"

    FAILED = "failed"


# =============================================================================
# MODEL
# =============================================================================


class Project(BaseModel):
    """
    Represents the entire generated backend project.
    """

    model_config = ConfigDict(
        validate_assignment=True,
        arbitrary_types_allowed=True,
    )

    # -------------------------------------------------------------------------
    # Identity
    # -------------------------------------------------------------------------

    name: str

    description: str

    language: str = "python"

    framework: str = "FastAPI"

    version: str = "1.0.0"

    root_directory: Path

    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    # -------------------------------------------------------------------------
    # Lifecycle
    # -------------------------------------------------------------------------

    status: ProjectStatus = ProjectStatus.CREATED

    # -------------------------------------------------------------------------
    # Structure
    # -------------------------------------------------------------------------

    entry_point: Path | None = None

    files: list[GeneratedFile] = Field(default_factory=list)

    dependencies: list[str] = Field(default_factory=list)

    environment_variables: dict[str, str] = Field(default_factory=dict)

    # -------------------------------------------------------------------------
    # Metadata
    # -------------------------------------------------------------------------

    tags: list[str] = Field(default_factory=list)

    metadata: dict[str, str] = Field(default_factory=dict)

    # -------------------------------------------------------------------------
    # Progress
    # -------------------------------------------------------------------------

    completed_steps: list[str] = Field(default_factory=list)

    warnings: list[str] = Field(default_factory=list)

    errors: list[str] = Field(default_factory=list)

    # -------------------------------------------------------------------------
    # Convenience Properties
    # -------------------------------------------------------------------------

    @property
    def file_count(self) -> int:
        """
        Total number of project files.
        """
        return len(self.files)

    @property
    def python_files(self) -> list[GeneratedFile]:
        """
        Return all Python files.
        """
        return [file for file in self.files if file.is_python]

    @property
    def completed(self) -> bool:
        """
        True if project completed successfully.
        """
        return self.status == ProjectStatus.COMPLETED

    # -------------------------------------------------------------------------
    # File Management
    # -------------------------------------------------------------------------

    def add_file(self, file: GeneratedFile) -> None:
        """
        Add a generated file.
        """
        self.files.append(file)

    def get_file(self, relative_path: str) -> GeneratedFile | None:
        """
        Retrieve a file by relative path.
        """
        for file in self.files:
            if str(file.path) == relative_path:
                return file

        return None

    def remove_file(self, relative_path: str) -> bool:
        """
        Remove a file by path.

        Returns
        -------
        True if removed.
        """

        file = self.get_file(relative_path)

        if file is None:
            return False

        self.files.remove(file)

        return True

    # -------------------------------------------------------------------------
    # Dependencies
    # -------------------------------------------------------------------------

    def add_dependency(self, dependency: str) -> None:
        """
        Add a dependency if not already present.
        """

        if dependency not in self.dependencies:
            self.dependencies.append(dependency)

    # -------------------------------------------------------------------------
    # Environment Variables
    # -------------------------------------------------------------------------

    def add_environment_variable(
        self,
        key: str,
        value: str,
    ) -> None:
        """
        Register an environment variable.
        """

        self.environment_variables[key] = value

    # -------------------------------------------------------------------------
    # Lifecycle
    # -------------------------------------------------------------------------

    def mark_status(
        self,
        status: ProjectStatus,
    ) -> None:
        """
        Update project status.
        """

        self.status = status

    def complete_step(
        self,
        step: str,
    ) -> None:
        """
        Record a completed pipeline step.
        """

        if step not in self.completed_steps:
            self.completed_steps.append(step)

    def add_warning(
        self,
        message: str,
    ) -> None:
        """
        Record a warning.
        """

        self.warnings.append(message)

    def add_error(
        self,
        message: str,
    ) -> None:
        """
        Record an error.
        """

        self.errors.append(message)

    # -------------------------------------------------------------------------
    # Validation
    # -------------------------------------------------------------------------

    @property
    def all_files_valid(self) -> bool:
        """
        True if every generated file passed validation.
        """

        return all(file.is_complete for file in self.files)

    @property
    def has_errors(self) -> bool:
        """
        True if the project contains recorded errors.
        """

        return len(self.errors) > 0
