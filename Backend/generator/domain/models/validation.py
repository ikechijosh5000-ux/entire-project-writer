"""
generator/domain/models/validation.py

Structured validation models.

Validation occurs after review and repair. It verifies that the generated
project is internally consistent, architecturally correct, and ready for
delivery.

Unlike ReviewReport, which evaluates code quality, ValidationReport
verifies correctness of the entire generated project.
"""

from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from pathlib import PurePosixPath

from pydantic import BaseModel, ConfigDict, Field


# ============================================================================
# ENUMS
# ============================================================================


class ValidationSeverity(StrEnum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class ValidationCategory(StrEnum):
    ARCHITECTURE = "architecture"
    DEPENDENCY = "dependency"
    IMPORT = "import"
    CONFIGURATION = "configuration"
    SECURITY = "security"
    ENVIRONMENT = "environment"
    TESTING = "testing"
    DOCUMENTATION = "documentation"
    DOCKER = "docker"
    CICD = "ci_cd"
    DATABASE = "database"
    RUNTIME = "runtime"


class ValidationStatus(StrEnum):
    PASSED = "passed"
    FAILED = "failed"
    PARTIAL = "partial"


# ============================================================================
# VALIDATION RESULT
# ============================================================================


class ValidationIssue(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str

    category: ValidationCategory

    severity: ValidationSeverity

    title: str

    description: str

    recommendation: str

    auto_fixable: bool = True

    file: PurePosixPath | None = None

    line: int | None = Field(
        default=None,
        ge=1,
    )

    confidence: float = Field(
        ge=0.0,
        le=1.0,
    )

    validator: str

    rule_id: str | None = None


# ============================================================================
# VALIDATION CHECK
# ============================================================================


class ValidationCheck(BaseModel):
    model_config = ConfigDict(validate_assignment=True)

    name: str

    passed: bool

    duration_ms: float = 0.0

    issues: list[ValidationIssue] = Field(
        default_factory=list,
    )

    metadata: dict[str, str] = Field(
        default_factory=dict,
    )

    @property
    def issue_count(self) -> int:

        return len(self.issues)


# ============================================================================
# VALIDATION METRICS
# ============================================================================


class ValidationMetrics(BaseModel):
    model_config = ConfigDict(frozen=True)

    architecture_score: float = Field(ge=0, le=100)

    security_score: float = Field(ge=0, le=100)

    dependency_score: float = Field(ge=0, le=100)

    documentation_score: float = Field(ge=0, le=100)

    testing_score: float = Field(ge=0, le=100)

    deployment_score: float = Field(ge=0, le=100)

    overall_score: float = Field(ge=0, le=100)


# ============================================================================
# VALIDATION REPORT
# ============================================================================


class ValidationReport(BaseModel):
    """
    Final project validation report.
    """

    model_config = ConfigDict(validate_assignment=True)

    status: ValidationStatus = ValidationStatus.PASSED

    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    checks: list[ValidationCheck] = Field(
        default_factory=list,
    )

    metrics: ValidationMetrics | None = None

    metadata: dict[str, str] = Field(
        default_factory=dict,
    )

    def add_check(
        self,
        check: ValidationCheck,
    ) -> None:

        self.checks.append(check)

        if not check.passed:
            self.status = ValidationStatus.FAILED

    @property
    def total_checks(self) -> int:

        return len(self.checks)

    @property
    def passed_checks(self) -> int:

        return sum(check.passed for check in self.checks)

    @property
    def failed_checks(self) -> int:

        return self.total_checks - self.passed_checks

    @property
    def total_issues(self) -> int:

        return sum(check.issue_count for check in self.checks)

    @property
    def project_ready(self) -> bool:

        return self.status == ValidationStatus.PASSED
