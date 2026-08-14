"""
generator/domain/models/requirements.py

Software Requirements Specification (SRS).

This module represents the normalized understanding of the user's
request.

It is produced by the Requirements Analyzer and becomes the foundation
for every downstream planning stage.

The rest of the generator should NEVER parse the raw user prompt again.

Everything should consume RequirementsSpecification instead.
"""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


# ============================================================================
# ENUMS
# ============================================================================


class ProjectComplexity(StrEnum):
    SIMPLE = "simple"
    MEDIUM = "medium"
    ADVANCED = "advanced"
    ENTERPRISE = "enterprise"


class RequirementPriority(StrEnum):
    REQUIRED = "required"
    RECOMMENDED = "recommended"
    OPTIONAL = "optional"


# ============================================================================
# REQUIREMENT
# ============================================================================


class Requirement(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str

    title: str

    description: str

    priority: RequirementPriority

    source: str = "user"


# ============================================================================
# FEATURE
# ============================================================================


class Feature(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: str

    enabled: bool = True

    description: str = ""

    required: bool = True


# ============================================================================
# CONSTRAINT
# ============================================================================


class Constraint(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: str

    value: str

    reason: str = ""


# ============================================================================
# ASSUMPTION
# ============================================================================


class Assumption(BaseModel):
    model_config = ConfigDict(frozen=True)

    description: str


# ============================================================================
# RISK
# ============================================================================


class Risk(BaseModel):
    model_config = ConfigDict(frozen=True)

    description: str

    mitigation: str


# ============================================================================
# CLARIFICATION
# ============================================================================


class ClarificationQuestion(BaseModel):
    model_config = ConfigDict(frozen=True)

    question: str

    reason: str

    blocking: bool = True


# ============================================================================
# ACCEPTANCE CRITERIA
# ============================================================================


class AcceptanceCriterion(BaseModel):
    model_config = ConfigDict(frozen=True)

    description: str


# ============================================================================
# MAIN MODEL
# ============================================================================


class RequirementsSpecification(BaseModel):
    """
    Normalized software requirements specification.
    """

    model_config = ConfigDict(
        validate_assignment=True,
    )

    project_name: str

    summary: str

    complexity: ProjectComplexity

    functional_requirements: list[Requirement] = Field(
        default_factory=list,
    )

    non_functional_requirements: list[Requirement] = Field(
        default_factory=list,
    )

    features: list[Feature] = Field(
        default_factory=list,
    )

    constraints: list[Constraint] = Field(
        default_factory=list,
    )

    assumptions: list[Assumption] = Field(
        default_factory=list,
    )

    risks: list[Risk] = Field(
        default_factory=list,
    )

    clarification_questions: list[ClarificationQuestion] = Field(
        default_factory=list,
    )

    acceptance_criteria: list[AcceptanceCriterion] = Field(
        default_factory=list,
    )

    technology_preferences: list[str] = Field(
        default_factory=list,
    )

    quality_attributes: list[str] = Field(
        default_factory=list,
    )

    metadata: dict[str, str] = Field(
        default_factory=dict,
    )

    @property
    def requires_clarification(self) -> bool:
        return any(question.blocking for question in self.clarification_questions)

    @property
    def total_requirements(self) -> int:
        return len(self.functional_requirements) + len(self.non_functional_requirements)

    @property
    def total_features(self) -> int:
        return len(self.features)
