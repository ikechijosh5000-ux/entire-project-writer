"""
generator/models/file.py

Defines the GeneratedFile model used throughout the project generation
pipeline.

A GeneratedFile represents a single file in the generated project and
contains metadata used by planners, generators, reviewers, validators,
repair agents, and exporters.
"""

from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field


# =============================================================================
# ENUMS
# =============================================================================


class FileType(StrEnum):
    """
    Supported file categories.
    """

    SOURCE = "source"
    CONFIG = "config"
    TEST = "test"
    DOCUMENTATION = "docs"
    SCRIPT = "script"
    ASSET = "asset"
    OTHER = "other"


class FileStatus(StrEnum):
    """
    Current lifecycle state of a generated file.
    """

    PENDING = "pending"

    GENERATED = "generated"

    REVIEWED = "reviewed"

    REPAIRED = "repaired"

    VALIDATED = "validated"

    FAILED = "failed"


# =============================================================================
# MODEL
# =============================================================================


class GeneratedFile(BaseModel):
    """
    Represents one project file.

    This object is shared across the entire generation pipeline.

    Example
    -------
    app/models/user.py

        ↓

    Generated

        ↓

    Reviewed

        ↓

    Repaired

        ↓

    Validated
    """

    model_config = ConfigDict(
        validate_assignment=True,
        arbitrary_types_allowed=True,
    )

    # -------------------------------------------------------------------------
    # Identity
    # -------------------------------------------------------------------------

    path: Path = Field(description="Relative project path.")

    language: str | None = Field(default=None, description="Programming language.")

    file_type: FileType = Field(
        default=FileType.SOURCE,
    )

    # -------------------------------------------------------------------------
    # Content
    # -------------------------------------------------------------------------

    content: str = ""

    summary: str = ""

    # -------------------------------------------------------------------------
    # Lifecycle
    # -------------------------------------------------------------------------

    status: FileStatus = FileStatus.PENDING

    generated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    # -------------------------------------------------------------------------
    # Validation
    # -------------------------------------------------------------------------

    syntax_valid: bool = False

    lint_passed: bool = False

    type_check_passed: bool = False

    tests_passed: bool = False

    security_checked: bool = False

    # -------------------------------------------------------------------------
    # Review
    # -------------------------------------------------------------------------

    review_notes: list[str] = Field(default_factory=list)

    repair_history: list[str] = Field(default_factory=list)

    # -------------------------------------------------------------------------
    # Utility Properties
    # -------------------------------------------------------------------------

    @property
    def filename(self) -> str:
        """
        Return filename only.
        """
        return self.path.name

    @property
    def extension(self) -> str:
        """
        Return file extension.
        """
        return self.path.suffix

    @property
    def parent_directory(self) -> Path:
        """
        Return parent directory.
        """
        return self.path.parent

    # -------------------------------------------------------------------------
    # Lifecycle Methods
    # -------------------------------------------------------------------------

    def mark_generated(self) -> None:
        """
        Mark file as generated.
        """
        self.status = FileStatus.GENERATED

    def mark_reviewed(self) -> None:
        """
        Mark file as reviewed.
        """
        self.status = FileStatus.REVIEWED

    def mark_repaired(self, note: str | None = None) -> None:
        """
        Mark file as repaired.
        """

        self.status = FileStatus.REPAIRED

        if note:
            self.repair_history.append(note)

    def mark_validated(self) -> None:
        """
        Mark file as validated.
        """
        self.status = FileStatus.VALIDATED

    def mark_failed(self, reason: str) -> None:
        """
        Mark file as failed.
        """

        self.status = FileStatus.FAILED

        self.review_notes.append(reason)

    # -------------------------------------------------------------------------
    # Validation
    # -------------------------------------------------------------------------

    @property
    def is_python(self) -> bool:
        """
        True if file is Python source.
        """

        return self.language == "python" or self.extension == ".py"

    @property
    def is_complete(self) -> bool:
        """
        Returns True only if every validation stage passed.
        """

        return (
            self.syntax_valid
            and self.lint_passed
            and self.type_check_passed
            and self.tests_passed
            and self.security_checked
        )
