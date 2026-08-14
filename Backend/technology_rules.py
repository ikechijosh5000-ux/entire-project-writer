from generator.application.rules.base_rule import BaseRule

from generator.domain.models.rule_result import (
    DecisionType,
    RuleDecision,
)


class PostgreSQLRule(BaseRule):
    def applies(
        self,
        requirements,
    ):

        return any(feature.name == "PostgreSQL" for feature in requirements.features)

    def execute(
        self,
        requirements,
    ):

        return [
            RuleDecision(
                rule_name="PostgreSQLRule",
                decision_type=DecisionType.TECHNOLOGY,
                key="database",
                value="postgresql",
                confidence=0.99,
            ),
            RuleDecision(
                rule_name="PostgreSQLRule",
                decision_type=DecisionType.DEPENDENCY,
                key="orm",
                value="sqlalchemy",
                confidence=0.98,
            ),
            RuleDecision(
                rule_name="PostgreSQLRule",
                decision_type=DecisionType.DEPENDENCY,
                key="migration",
                value="alembic",
                confidence=0.98,
            ),
        ]
