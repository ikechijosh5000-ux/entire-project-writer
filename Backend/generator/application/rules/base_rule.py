"""
Base rule interface.

Every planning rule in the generator inherits from this class.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from generator.domain.models.requirements import (
    RequirementsSpecification,
)


class BaseRule(ABC):
    @abstractmethod
    def applies(
        self,
        requirements: RequirementsSpecification,
    ) -> bool:
        """
        Determines whether the rule should execute.
        """

    @abstractmethod
    def execute(
        self,
        requirements: RequirementsSpecification,
    ):
        """
        Returns one or more planning decisions.
        """
