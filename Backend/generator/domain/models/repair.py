"""
generator/domain/models/repair.py

Structured repair models.

The repair engine consumes ReviewReport and ValidationReport and
produces a RepairReport describing every repair attempt.

The RepairReport becomes the input for another review/validation cycle,
allowing the generator to implement a controlled self-healing pipeline.
"""

from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from pathlib import PurePosixPath

from pydantic import BaseModel, ConfigDict, Field


# ============================================================================
# ENUMS
# ============================================================================


class RepairStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    PARTIAL = "partial"
    FAILED = "failed"


class RepairSource(StrEnum):
    REVIEW = "review"
    VALIDATION = "validation"
    MANUAL = "manual"


class RepairStrategy(StrEnum):
    PATCH = "patch"
    REGENERATE_FILE = "regenerate_file"
    REGENERATE_MODULE = "regenerate_module"
    REWRITE_SECTION = "rewrite_section"
    MANUAL_INTERVENTION = "manual_intervention"


# ============================================================================
# REPAIR ACTION
# ============================================================================


class RepairAction(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str

    issue_id: str

    source: RepairSource

    strategy: RepairStrategy

    target_file: PurePosixPath

    description: str

    success: bool

    attempts: int = Field(
        default=1,
        ge=1,
    )

    duration_ms: float = 0.0

    tokens_used: int = 0

    confidence: float = Field(
        ge=0.0,
        le=1.0,
    )

    metadata: dict[str, str] = Field(
        default_factory=dict,
    )


# ============================================================================
# FILE REPAIR
# ============================================================================


class FileRepair(BaseModel):
    model_config = ConfigDict(validate_assignment=True)

    file: PurePosixPath

    actions: list[RepairAction] = Field(
        default_factory=list,
    )

    def add_action(
        self,
        action: RepairAction,
    ) -> None:

        self.actions.append(action)

    @property
    def total_actions(self) -> int:

        return len(self.actions)

    @property
    def successful_actions(self) -> int:

        return sum(action.success for action in self.actions)

    @property
    def failed_actions(self) -> int:

        return self.total_actions - self.successful_actions


# ============================================================================
# REPAIR METRICS
# ============================================================================


class RepairMetrics(BaseModel):
    model_config = ConfigDict(frozen=True)

    repaired_issues: int

    failed_repairs: int

    retry_count: int

    tokens_used: int

    total_duration_ms: float

    repair_rate: float = Field(
        ge=0,
        le=100,
    )


# ============================================================================
# REPAIR REPORT
# ============================================================================


class RepairReport(BaseModel):
    """
    Complete repair report for one generation cycle.
    """

    model_config = ConfigDict(validate_assignment=True)

    status: RepairStatus = RepairStatus.PENDING

    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    files: list[FileRepair] = Field(
        default_factory=list,
    )

    metrics: RepairMetrics | None = None

    metadata: dict[str, str] = Field(
        default_factory=dict,
    )

    def add_file_repair(
        self,
        repair: FileRepair,
    ) -> None:

        self.files.append(repair)

    @property
    def total_files(self) -> int:

        return len(self.files)

    @property
    def total_actions(self) -> int:

        return sum(file.total_actions for file in self.files)

    @property
    def successful_actions(self) -> int:

        return sum(file.successful_actions for file in self.files)

    @property
    def failed_actions(self) -> int:

        return sum(file.failed_actions for file in self.files)

    @property
    def requires_revalidation(self) -> bool:
        """
        Any successful repair should trigger another validation cycle.
        """

        return self.successful_actions > 0

    @property
    def requires_rereview(self) -> bool:
        """
        Any code modification should also trigger another review cycle.
        """

        return self.successful_actions > 0

