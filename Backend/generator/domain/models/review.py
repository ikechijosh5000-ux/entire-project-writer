"""
generator/domain/models/review.py

Structured code review models.

Review reports are generated after each file (or batch of files)
is produced. They provide machine-readable feedback for the repair
engine and validation pipeline.

The RepairService should consume these models directly rather than
parsing free-form LLM responses.
"""

from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from pathlib import PurePosixPath

from pydantic import BaseModel, ConfigDict, Field


# ============================================================
# ENUMS
# ============================================================


class ReviewSeverity(StrEnum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class ReviewCategory(StrEnum):
    ARCHITECTURE = "architecture"
    STYLE = "style"
    DOCUMENTATION = "documentation"
    SECURITY = "security"
    PERFORMANCE = "performance"
    TESTING = "testing"
    TYPE_HINTS = "type_hints"
    VALIDATION = "validation"
    DEPENDENCIES = "dependencies"
    IMPORTS = "imports"
    API_DESIGN = "api_design"
    DATABASE = "database"


class ReviewStatus(StrEnum):
    PASSED = "passed"
    FAILED = "failed"
    PARTIAL = "partial"


# ============================================================
# REVIEW ISSUE
# ============================================================


class ReviewIssue(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str

    category: ReviewCategory

    severity: ReviewSeverity

    title: str

    description: str

    recommendation: str

    auto_fixable: bool = True

    confidence: float = Field(
        ge=0.0,
        le=1.0,
    )

    file: PurePosixPath

    line: int | None = Field(
        default=None,
        ge=1,
    )

    column: int | None = Field(
        default=None,
        ge=1,
    )

    rule_id: str | None = None


# ============================================================
# FILE REVIEW
# ============================================================


class FileReview(BaseModel):
    model_config = ConfigDict(validate_assignment=True)

    file: PurePosixPath

    passed: bool = True

    issues: list[ReviewIssue] = Field(
        default_factory=list,
    )

    review_duration_ms: float = 0.0

    tokens_used: int = 0

    def add_issue(
        self,
        issue: ReviewIssue,
    ) -> None:

        self.issues.append(issue)

        self.passed = False

    @property
    def issue_count(self) -> int:

        return len(self.issues)

    @property
    def critical_count(self) -> int:

        return sum(issue.severity == ReviewSeverity.CRITICAL for issue in self.issues)


# ============================================================
# REVIEW REPORT
# ============================================================


class ReviewReport(BaseModel):
    """
    Complete review report for a generation run.
    """

    model_config = ConfigDict(validate_assignment=True)

    status: ReviewStatus = ReviewStatus.PASSED

    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    files: list[FileReview] = Field(
        default_factory=list,
    )

    metadata: dict[str, str] = Field(
        default_factory=dict,
    )

    def add_file_review(
        self,
        review: FileReview,
    ) -> None:

        self.files.append(review)

        if not review.passed:
            self.status = ReviewStatus.FAILED

    @property
    def total_files(self) -> int:

        return len(self.files)

    @property
    def total_issues(self) -> int:

        return sum(review.issue_count for review in self.files)

    @property
    def critical_issues(self) -> int:

        return sum(review.critical_count for review in self.files)

    @property
    def auto_fixable_issues(self) -> int:

        return sum(
            1 for review in self.files for issue in review.issues if issue.auto_fixable
        )
