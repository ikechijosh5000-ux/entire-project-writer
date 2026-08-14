"""
generator/config/settings.py

Application settings loaded from environment variables.

This module provides a single validated Settings instance that should be
used throughout the application. Never call os.getenv() directly anywhere
else in the project.

Requirements:
    pip install pydantic pydantic-settings python-dotenv
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr, HttpUrl
from pydantic_settings import BaseSettings, SettingsConfigDict

from generator.config.constants import ROOT_DIR


class Settings(BaseSettings):
    """
    Strongly typed application settings.

    Values are loaded from:
        1. Environment variables
        2. .env file
        3. Default values
    """

    model_config = SettingsConfigDict(
        env_file=ROOT_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ============================================================
    # APPLICATION
    # ============================================================

    app_name: str = "AI Backend Project Generator"

    environment: str = Field(
        default="development",
        description="Application environment",
    )

    debug: bool = False

    # ============================================================
    # OPENROUTER
    # ============================================================

    openrouter_api_key: SecretStr

    openrouter_base_url: HttpUrl = Field(
        default="https://openrouter.ai/api/v1",
    )

    openrouter_model: str = "openai/gpt-oss-120b"

    # ============================================================
    # GENERATION
    # ============================================================

    temperature: float = Field(
        default=0.2,
        ge=0.0,
        le=2.0,
    )

    max_tokens: int = Field(
        default=32768,
        gt=0,
    )

    timeout: int = Field(
        default=300,
        gt=0,
    )

    retries: int = Field(
        default=10,
        ge=0,
    )

    # ============================================================
    # OUTPUT
    # ============================================================

    output_directory: Path = ROOT_DIR / "output"

    logs_directory: Path = ROOT_DIR / "logs"

    # ============================================================
    # LOGGING
    # ============================================================

    log_level: str = "INFO"

    # ============================================================
    # VALIDATION
    # ============================================================

    enable_black: bool = True

    enable_ruff: bool = True

    enable_mypy: bool = True

    enable_pytest: bool = True

    enable_pip_audit: bool = True

    # ============================================================
    # REVIEW PIPELINE
    # ============================================================

    enable_code_review: bool = True

    enable_security_review: bool = True

    enable_performance_review: bool = True

    enable_repair: bool = True


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """
    Return the singleton Settings instance.

    The object is cached so configuration is only loaded once
    during application startup.

    Returns:
        Settings
    """
    return Settings()