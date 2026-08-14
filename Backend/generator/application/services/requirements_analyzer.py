"""
generator/application/services/requirements_analyzer.py

Requirements analysis service.

Converts a raw natural-language user request into a normalized
RequirementsSpecification.

This service is responsible for understanding the user's intent,
identifying missing information, detecting ambiguities, and producing
the canonical requirements model used by the rest of the generation
pipeline.
"""

from __future__ import annotations

import re

from generator.domain.models.requirements import (
    AcceptanceCriterion,
    ClarificationQuestion,
    Feature,
    ProjectComplexity,
    Requirement,
    RequirementPriority,
    RequirementsSpecification,
)


class RequirementsAnalyzer:
    """
    Converts user prompts into structured software requirements.
    """

    def analyze(
        self,
        prompt: str,
    ) -> RequirementsSpecification:

        prompt = self._normalize(prompt)

        complexity = self._detect_complexity(prompt)

        specification = RequirementsSpecification(
            project_name=self._extract_project_name(prompt),
            summary=prompt,
            complexity=complexity,
        )

        specification.features.extend(self._detect_features(prompt))

        specification.functional_requirements.extend(
            self._functional_requirements(prompt)
        )

        specification.non_functional_requirements.extend(
            self._non_functional_requirements(prompt)
        )

        specification.clarification_questions.extend(self._clarifications(prompt))

        specification.acceptance_criteria.extend(self._acceptance_criteria())

        return specification

    # ---------------------------------------------------------

    def _normalize(
        self,
        text: str,
    ) -> str:

        text = text.strip()

        text = re.sub(r"\s+", " ", text)

        return text

    # ---------------------------------------------------------

    def _extract_project_name(
        self,
        prompt: str,
    ) -> str:

        return "Generated Backend Project"

    # ---------------------------------------------------------

    def _detect_complexity(
        self,
        prompt: str,
    ) -> ProjectComplexity:

        prompt = prompt.lower()

        enterprise_keywords = [
            "enterprise",
            "microservices",
            "payments",
            "multi tenant",
            "distributed",
            "production",
        ]

        advanced_keywords = [
            "docker",
            "redis",
            "celery",
            "authentication",
            "authorization",
            "monitoring",
        ]

        score = 0

        for keyword in enterprise_keywords:
            if keyword in prompt:
                score += 2

        for keyword in advanced_keywords:
            if keyword in prompt:
                score += 1

        if score >= 8:
            return ProjectComplexity.ENTERPRISE

        if score >= 4:
            return ProjectComplexity.ADVANCED

        if score >= 2:
            return ProjectComplexity.MEDIUM

        return ProjectComplexity.SIMPLE

    # ---------------------------------------------------------

    def _detect_features(
        self,
        prompt: str,
    ) -> list[Feature]:

        prompt = prompt.lower()

        mappings = {
            "jwt": "JWT Authentication",
            "oauth": "OAuth",
            "redis": "Redis",
            "docker": "Docker",
            "postgres": "PostgreSQL",
            "mongodb": "MongoDB",
            "swagger": "Swagger",
            "testing": "Testing",
            "email": "Email",
            "celery": "Background Jobs",
        }

        features = []

        for keyword, feature_name in mappings.items():
            if keyword in prompt:
                features.append(
                    Feature(
                        name=feature_name,
                        enabled=True,
                    )
                )

        return features

    # ---------------------------------------------------------

    def _functional_requirements(
        self,
        prompt: str,
    ) -> list[Requirement]:

        return [
            Requirement(
                id="FR-001",
                title="Backend API",
                description="Provide REST API endpoints.",
                priority=RequirementPriority.REQUIRED,
            )
        ]

    # ---------------------------------------------------------

    def _non_functional_requirements(
        self,
        prompt: str,
    ) -> list[Requirement]:

        return [
            Requirement(
                id="NFR-001",
                title="Production Ready",
                description="Follow production standards.",
                priority=RequirementPriority.REQUIRED,
            )
        ]

    # ---------------------------------------------------------

    def _clarifications(
        self,
        prompt: str,
    ) -> list[ClarificationQuestion]:

        questions = []

        lower = prompt.lower()

        if "database" not in lower:
            questions.append(
                ClarificationQuestion(
                    question="Which database should be used?",
                    reason="Database was not specified.",
                )
            )

        if "fastapi" not in lower and "django" not in lower:
            questions.append(
                ClarificationQuestion(
                    question="Which Python framework should be used?",
                    reason="Framework not specified.",
                )
            )

        return questions

    # ---------------------------------------------------------

    def _acceptance_criteria(
        self,
    ) -> list[AcceptanceCriterion]:

        return [
            AcceptanceCriterion(description="Project builds successfully."),
            AcceptanceCriterion(description="All generated code passes validation."),
            AcceptanceCriterion(description="Architecture follows best practices."),
        ]
