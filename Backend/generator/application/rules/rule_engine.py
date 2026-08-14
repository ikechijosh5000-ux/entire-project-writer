from __future__ import annotations

from generator.application.rules.base_rule import BaseRule
from generator.domain.models.requirements import (
    RequirementsSpecification,
)
from generator.domain.models.rule_result import RuleDecision


class RuleEngine:
    def __init__(self):

        self._rules: list[BaseRule] = []

    def register(
        self,
        rule: BaseRule,
    ):

        self._rules.append(rule)

    def evaluate(
        self,
        requirements: RequirementsSpecification,
    ) -> list[RuleDecision]:

        decisions = []

        for rule in self._rules:
            if rule.applies(requirements):
                decisions.extend(rule.execute(requirements))

        return decisions
