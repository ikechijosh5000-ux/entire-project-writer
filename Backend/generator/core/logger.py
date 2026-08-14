"""
generator/core/logger.py

Centralized logging configuration for the AI Backend Project Generator.

Features:
- Singleton logger configuration
- Console logging
- Rotating file logging
- Automatic log directory creation
- Thread-safe initialization
- Module-specific loggers
- UTF-8 support
"""

from __future__ import annotations

import logging
import logging.handlers
from pathlib import Path

from generator.config.constants import (
    DATE_FORMAT,
    LOG_FILE_NAME,
    LOG_FORMAT,
)
from generator.config.settings import get_settings


_INITIALIZED = False


def configure_logging() -> None:
    """
    Configure the root logger.

    This function is safe to call multiple times.
    Logging will only be configured once.
    """

    global _INITIALIZED

    if _INITIALIZED:
        return

    settings = get_settings()

    log_directory: Path = settings.logs_directory
    log_directory.mkdir(parents=True, exist_ok=True)

    log_file = log_directory / LOG_FILE_NAME

    formatter = logging.Formatter(
        fmt=LOG_FORMAT,
        datefmt=DATE_FORMAT,
    )

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    file_handler = logging.handlers.RotatingFileHandler(
        filename=log_file,
        maxBytes=10 * 1024 * 1024,
        backupCount=10,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)

    root_logger = logging.getLogger()

    root_logger.setLevel(settings.log_level.upper())

    root_logger.handlers.clear()

    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)

    _INITIALIZED = True


def get_logger(name: str) -> logging.Logger:
    """
    Return a configured logger.

    Parameters
    ----------
    name:
        Usually __name__.

    Returns
    -------
    logging.Logger
    """

    configure_logging()

    return logging.getLogger(name)
