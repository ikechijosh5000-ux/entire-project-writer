"""
generator/domain/models/task_status.py

Task execution status definitions.

This module defines the lifecycle states of a generation task.

The status values are intentionally framework-agnostic and may be
used by planners, execution engines, repair systems, monitoring,
and future distributed workers.
"""

from __future__ import annotations

from enum import StrEnum


class TaskStatus(StrEnum):
    """
    Represents the lifecycle state of a generation task.

    State transitions:

        PENDING
            │
            ▼
         READY
            │
            ▼
        RUNNING
         /     \
        ▼       ▼
 COMPLETED   FAILED
                  │
                  ▼
             RETRYING
                  │
         ┌────────┴────────┐
         ▼                 ▼
    RUNNING            CANCELLED

    Optional states:

        BLOCKED
        SKIPPED
    """

    # ---------------------------------------------------------
    # Initial States
    # ---------------------------------------------------------

    PENDING = "pending"
    """
    Task exists but has not yet been evaluated.
    """

    READY = "ready"
    """
    All dependencies have completed successfully and
    the task is ready for execution.
    """

    BLOCKED = "blocked"
    """
    Waiting for one or more dependencies.
    """

    # ---------------------------------------------------------
    # Active States
    # ---------------------------------------------------------

    RUNNING = "running"
    """
    Task is currently executing.
    """

    RETRYING = "retrying"
    """
    Previous execution failed and another attempt
    has been scheduled.
    """

    # ---------------------------------------------------------
    # Terminal Success
    # ---------------------------------------------------------

    COMPLETED = "completed"
    """
    Task completed successfully.
    """

    # ---------------------------------------------------------
    # Terminal Failure
    # ---------------------------------------------------------

    FAILED = "failed"
    """
    Task failed permanently.
    """

    CANCELLED = "cancelled"
    """
    Task was cancelled before completion.
    """

    SKIPPED = "skipped"
    """
    Task intentionally skipped because
    generation was unnecessary.
    """

    # ---------------------------------------------------------

    @property
    def is_terminal(self) -> bool:
        """
        Returns True if the task has reached a terminal state.
        """

        return self in {
            TaskStatus.COMPLETED,
            TaskStatus.FAILED,
            TaskStatus.CANCELLED,
            TaskStatus.SKIPPED,
        }

    # ---------------------------------------------------------

    @property
    def is_active(self) -> bool:
        """
        Returns True if the task is actively executing.
        """

        return self in {
            TaskStatus.RUNNING,
            TaskStatus.RETRYING,
        }

    # ---------------------------------------------------------

    @property
    def can_retry(self) -> bool:
        """
        Returns True if the task is eligible for retry.
        """

        return self is TaskStatus.FAILED

    # ---------------------------------------------------------

    @property
    def waiting(self) -> bool:
        """
        Returns True if the task is waiting
        for execution.
        """

        return self in {
            TaskStatus.PENDING,
            TaskStatus.READY,
            TaskStatus.BLOCKED,
        }

    # ---------------------------------------------------------

    @property
    def successful(self) -> bool:
        """
        Returns True if the task completed successfully.
        """

        return self is TaskStatus.COMPLETED
