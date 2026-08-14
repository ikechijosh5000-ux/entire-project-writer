"""
generator/application/generation/task_prioritizer.py

Task Prioritizer

Responsible for calculating execution priority for GenerationTasks.

Priority is determined using multiple weighted factors instead of
simple phase ordering.

Responsibilities
----------------
- Calculate dependency depth
- Detect critical path tasks
- Prioritize foundational files
- Consider token cost
- Consider dependency count
- Produce deterministic execution ordering

This class never executes tasks.
"""

from __future__ import annotations

from collections import defaultdict
from typing import Iterable

from generator.domain.models.generation_task import GenerationTask


class TaskPrioritizer:
    """
    Calculates task execution priority.

    Higher priority values execute first.

    Priority Formula (default)

        Base Priority
        + Critical Path Bonus
        + Dependency Depth Bonus
        + Foundation Bonus
        - Token Cost Penalty
    """

    # ---------------------------------------------------------

    FOUNDATION_PATHS = (
        "core/",
        "config/",
        "settings",
        "database",
        "db/",
        "models/",
    )

    FOUNDATION_BONUS = 100

    CRITICAL_PATH_BONUS = 75

    DEPENDENCY_DEPTH_WEIGHT = 10

    TOKEN_WEIGHT = 500

    # ---------------------------------------------------------

    def prioritize(
        self,
        tasks: Iterable[GenerationTask],
    ) -> list[GenerationTask]:
        """
        Calculate priority for every task.

        Returns a new ordered list.
        """

        tasks = list(tasks)

        depth_map = self._calculate_dependency_depth(tasks)

        for task in tasks:
            priority = self._calculate_priority(
                task,
                depth_map,
            )

            task.priority = priority

        return sorted(
            tasks,
            key=lambda t: (
                -t.priority,
                t.phase,
                t.file_path,
            ),
        )

    # ---------------------------------------------------------

    def _calculate_priority(
        self,
        task: GenerationTask,
        depth_map: dict[str, int],
    ) -> int:

        priority = 100

        # ------------------------------
        # Foundation Files
        # ------------------------------

        if self._is_foundation_file(task):
            priority += self.FOUNDATION_BONUS

        # ------------------------------
        # Critical Path
        # ------------------------------

        if self._is_critical(task):
            priority += self.CRITICAL_PATH_BONUS

        # ------------------------------
        # Dependency Depth
        # ------------------------------

        priority += depth_map.get(task.id, 0) * self.DEPENDENCY_DEPTH_WEIGHT

        # ------------------------------
        # Token Penalty
        # ------------------------------

        priority -= task.estimated_tokens // self.TOKEN_WEIGHT

        return max(priority, 0)

    # ---------------------------------------------------------

    def _is_foundation_file(
        self,
        task: GenerationTask,
    ) -> bool:

        path = task.file_path.lower()

        return any(keyword in path for keyword in self.FOUNDATION_PATHS)

    # ---------------------------------------------------------

    def _is_critical(
        self,
        task: GenerationTask,
    ) -> bool:

        return len(task.dependencies) == 0

    # ---------------------------------------------------------

    def _calculate_dependency_depth(
        self,
        tasks: Iterable[GenerationTask],
    ) -> dict[str, int]:

        task_lookup = {task.id: task for task in tasks}

        cache: dict[str, int] = {}

        def depth(task_id: str) -> int:

            if task_id in cache:
                return cache[task_id]

            task = task_lookup.get(task_id)

            if task is None:
                return 0

            if not task.dependencies:
                cache[task_id] = 0

                return 0

            result = 1 + max(depth(dep) for dep in task.dependencies)

            cache[task_id] = result

            return result

        for task in tasks:
            depth(task.id)

        return cache

    # ---------------------------------------------------------

    def group_by_priority(
        self,
        tasks: Iterable[GenerationTask],
    ) -> dict[int, list[GenerationTask]]:
        """
        Group tasks by priority score.
        """

        groups = defaultdict(list)

        for task in tasks:
            groups[task.priority].append(task)

        return dict(groups)

    # ---------------------------------------------------------

    def summary(
        self,
        tasks: Iterable[GenerationTask],
    ) -> dict:

        tasks = list(tasks)

        if not tasks:
            return {
                "count": 0,
            }

        priorities = [task.priority for task in tasks]

        return {
            "count": len(tasks),
            "highest_priority": max(priorities),
            "lowest_priority": min(priorities),
            "average_priority": (sum(priorities) / len(priorities)),
        }
