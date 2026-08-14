-"""
generator/config.py

Application bootstrap.

This module is responsible for initializing all infrastructure required
by the application before project generation begins.

Responsibilities
----------------
- Load validated settings
- Configure logging
- Create required directories
- Validate configuration
- Create the default LLM provider
- Build the application context

This module should be called exactly once during application startup.
"""

from __future__ import annotations

from dataclasses import dataclass

from generator.config.settings import Settings, get_settings
from generator.core.logger import configure_logging, get_logger
from generator.llm.base import LLMProvider
from generator.llm.factory import LLMFactory
from generator.utils.files import ensure_directory

logger = get_logger(__name__)


# =============================================================================
# APPLICATION CONTEXT
# =============================================================================


@dataclass(slots=True)
class ApplicationContext:
    """
    Shared application infrastructure.

    This object is passed throughout the application rather than relying
    on global state.
    """

    settings: Settings

    provider: LLMProvider


# =============================================================================
# STARTUP
# =============================================================================


def bootstrap() -> ApplicationContext:
    """
    Initialize the application.

    Returns
    -------
    ApplicationContext
    """

    # ---------------------------------------------------------
    # Load configuration
    # ---------------------------------------------------------

    settings = get_settings()

    # ---------------------------------------------------------
    # Configure logging
    # ---------------------------------------------------------

    configure_logging()

    logger.info("Logging initialized.")

    # ---------------------------------------------------------
    # Ensure directories exist
    # ---------------------------------------------------------

    ensure_directory(settings.output_directory)

    ensure_directory(settings.logs_directory)

    logger.info("Application directories verified.")

    # ---------------------------------------------------------
    # Create provider
    # ---------------------------------------------------------

    provider = LLMFactory.create()

    logger.info(
        "Using provider '%s' (%s)",
        provider.provider_name,
        provider.model,
    )

    # ---------------------------------------------------------
    # Health Check
    # ---------------------------------------------------------

    if not provider.health_check():
        raise RuntimeError("LLM provider failed startup health check.")

    logger.info("Provider health check passed.")

    # ---------------------------------------------------------
    # Build Context
    # ---------------------------------------------------------

    context = ApplicationContext(
        settings=settings,
        provider=provider,
    )

    logger.info("Application bootstrap complete.")

    return context
