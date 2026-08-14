from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict


class DecisionType(StrEnum):
    TECHNOLOGY = "technology"

    COMPONENT = "component"

    LAYER = "layer"

    DEPENDENCY = "dependency"

    CONFIGURATION = "configuration"


class RuleDecision(BaseModel):
    model_config = ConfigDict(frozen=True)

    rule_name: str

    decision_type: DecisionType

    key: str

    value: str

    confidence: float
