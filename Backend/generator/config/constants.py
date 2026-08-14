"""
generator/config/constants.py

Application-wide immutable constants.

This module contains only constants that should never change during runtime.
It centralizes configuration defaults, directory names, retry settings,
supported providers, logging formats, and file classifications.
"""

from __future__ import annotations

from pathlib import Path

# =============================================================================
# PROJECT INFORMATION
# =============================================================================

APP_NAME: str = "AI Backend Project Generator"

APP_VERSION: str = "1.0.0"

AUTHOR: str = "OpenAI Generator Framework"

PYTHON_VERSION: str = "3.12"

# =============================================================================
# ROOT DIRECTORIES
# =============================================================================

ROOT_DIR: Path = Path(__file__).resolve().parents[2]

OUTPUT_DIR: Path = ROOT_DIR / "output"

LOG_DIR: Path = ROOT_DIR / "logs"

PROMPTS_DIR: Path = ROOT_DIR / "generator" / "prompts"

TEMPLATES_DIR: Path = ROOT_DIR / "generator" / "templates"

TESTS_DIR: Path = ROOT_DIR / "tests"

# =============================================================================
# LLM SETTINGS
# =============================================================================

DEFAULT_PROVIDER: str = "openrouter"

DEFAULT_MODEL: str = "openai/gpt-oss-120b"

DEFAULT_TEMPERATURE: float = 0.2

DEFAULT_MAX_TOKENS: int = 32768

DEFAULT_TIMEOUT: int = 300

# =============================================================================
# RETRY SETTINGS
# =============================================================================

MAX_RETRIES: int = 10

INITIAL_BACKOFF_SECONDS: int = 1

MAX_BACKOFF_SECONDS: int = 30

RETRY_HTTP_STATUS: tuple[int, ...] = (
    429,
    500,
    502,
    503,
    504,
)

# =============================================================================
# LOGGING
# =============================================================================

LOG_LEVEL: str = "INFO"

LOG_FILE_NAME: str = "generator.log"

LOG_FORMAT: str = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"

DATE_FORMAT: str = "%Y-%m-%d %H:%M:%S"

# =============================================================================
# FILE TYPES
# =============================================================================

SOURCE_FILE = "source"

CONFIG_FILE = "config"

TEST_FILE = "test"

DOCUMENTATION_FILE = "docs"

SCRIPT_FILE = "script"

OTHER_FILE = "other"

SUPPORTED_FILE_TYPES: tuple[str, ...] = (
    SOURCE_FILE,
    CONFIG_FILE,
    TEST_FILE,
    DOCUMENTATION_FILE,
    SCRIPT_FILE,
    OTHER_FILE,
)

# =============================================================================
# LANGUAGES
# =============================================================================

LANGUAGE_PYTHON = "python"

LANGUAGE_JSON = "json"

LANGUAGE_YAML = "yaml"

LANGUAGE_MARKDOWN = "markdown"

LANGUAGE_TEXT = "text"

SUPPORTED_LANGUAGES: tuple[str, ...] = (
    LANGUAGE_PYTHON,
    LANGUAGE_JSON,
    LANGUAGE_YAML,
    LANGUAGE_MARKDOWN,
    LANGUAGE_TEXT,
)

# =============================================================================
# PROVIDERS
# =============================================================================

SUPPORTED_PROVIDERS: tuple[str, ...] = (
    "openrouter",
    "openai",
    "anthropic",
    "groq",
    "google",
    "ollama",
)

# =============================================================================
# PROJECT FILES
# =============================================================================

BLUEPRINT_FILE = "project_blueprint.json"

PROJECT_MEMORY_FILE = "project_memory.json"

GENERATION_REPORT = "generation_report.json"

# =============================================================================
# EXIT CODES
# =============================================================================

EXIT_SUCCESS = 0

EXIT_FAILURE = 1
