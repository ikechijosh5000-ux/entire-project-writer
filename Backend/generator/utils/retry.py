"""
generator/utils/retry.py

Generic retry utility with exponential backoff and optional jitter.

This module provides a reusable retry decorator for operations that may
fail temporarily, such as:

- HTTP requests
- LLM providers
- Database connections
- File operations
- External APIs

The retry mechanism is provider-agnostic and can be configured per use case.
"""

from __future__ import annotations

import random
import time
from collections.abc import Callable
from functools import wraps
from typing import Any, TypeVar

from generator.core.logger import get_logger

logger = get_logger(__name__)

T = TypeVar("T")


def retry(
    *,
    exceptions: tuple[type[Exception], ...],
    max_attempts: int = 5,
    initial_delay: float = 1.0,
    max_delay: float = 30.0,
    backoff_factor: float = 2.0,
    jitter: bool = True,
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """
    Retry a function using exponential backoff.

    Parameters
    ----------
    exceptions:
        Exception types that trigger a retry.

    max_attempts:
        Maximum number of attempts.

    initial_delay:
        Delay before first retry.

    max_delay:
        Maximum delay between retries.

    backoff_factor:
        Delay multiplier after each failure.

    jitter:
        Whether to add random jitter to reduce synchronized retries.

    Returns
    -------
    Decorated function.
    """

    def decorator(func: Callable[..., T]) -> Callable[..., T]:

        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> T:

            delay = initial_delay
            last_exception: Exception | None = None

            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)

                except exceptions as exc:
                    last_exception = exc

                    if attempt == max_attempts:
                        logger.exception(
                            "Maximum retry attempts reached for %s",
                            func.__name__,
                        )
                        raise

                    wait_time = min(delay, max_delay)

                    if jitter:
                        wait_time += random.uniform(
                            0,
                            wait_time * 0.25,
                        )

                    logger.warning(
                        ("Attempt %d/%d failed for %s. Retrying in %.2f seconds."),
                        attempt,
                        max_attempts,
                        func.__name__,
                        wait_time,
                    )

                    time.sleep(wait_time)

                    delay *= backoff_factor

            if last_exception is not None:
                raise last_exception

            raise RuntimeError("Retry mechanism reached an invalid state.")

        return wrapper

    return decorator
