"""
generator/exceptions.py

Custom exception hierarchy for the AI Backend Project Generator.

Every exception raised by the application should inherit from
GeneratorError.

Benefits:
- Easier error handling
- Better logging
- Cleaner debugging
- More specific exception catching
"""

from __future__ import annotations


class GeneratorError(Exception):
    """
    Base exception for the entire project.
    """

    default_message = "An unknown generator error occurred."

    def __init__(self, message: str | None = None):
        self.message = message or self.default_message
        super().__init__(self.message)


# =============================================================================
# CONFIGURATION
# =============================================================================


class ConfigurationError(GeneratorError):
    """
    Raised when application configuration is invalid.
    """

    default_message = "Invalid application configuration."


class EnvironmentVariableError(ConfigurationError):
    """
    Raised when a required environment variable is missing.
    """

    default_message = "Required environment variable is missing."


# =============================================================================
# LLM
# =============================================================================


class LLMError(GeneratorError):
    """
    Base class for LLM related errors.
    """

    default_message = "LLM request failed."


class APIConnectionError(LLMError):
    """
    Raised when the API cannot be reached.
    """

    default_message = "Unable to connect to the language model provider."


class APITimeoutError(LLMError):
    """
    Raised when the API request times out.
    """

    default_message = "The language model request timed out."


class RateLimitError(LLMError):
    """
    Raised when rate limiting occurs.
    """

    default_message = "Rate limit exceeded."


class AuthenticationError(LLMError):
    """
    Raised when authentication with the provider fails.
    """

    default_message = "Authentication failed."


class InvalidResponseError(LLMError):
    """
    Raised when the provider returns an invalid response.
    """

    default_message = "The provider returned an invalid response."


# =============================================================================
# PLANNING
# =============================================================================


class PlanningError(GeneratorError):
    """
    Raised when project planning fails.
    """

    default_message = "Project planning failed."


class BlueprintError(PlanningError):
    """
    Raised when the project blueprint is invalid.
    """

    default_message = "Blueprint generation failed."


# =============================================================================
# GENERATION
# =============================================================================


class GenerationError(GeneratorError):
    """
    Raised during source code generation.
    """

    default_message = "File generation failed."


class FileGenerationError(GenerationError):
    """
    Raised when an individual file cannot be generated.
    """

    default_message = "Unable to generate file."


class DependencyResolutionError(GenerationError):
    """
    Raised when dependencies cannot be resolved.
    """

    default_message = "Dependency resolution failed."


# =============================================================================
# VALIDATION
# =============================================================================


class ValidationError(GeneratorError):
    """
    Raised when validation fails.
    """

    default_message = "Validation failed."


class SyntaxValidationError(ValidationError):
    """
    Raised when generated code contains syntax errors.
    """

    default_message = "Syntax validation failed."


class TypeValidationError(ValidationError):
    """
    Raised when static type checking fails.
    """

    default_message = "Type validation failed."


class TestFailureError(ValidationError):
    """
    Raised when automated tests fail.
    """

    default_message = "Project tests failed."


# =============================================================================
# REPAIR
# =============================================================================


class RepairError(GeneratorError):
    """
    Raised when automatic repair fails.
    """

    default_message = "Automatic repair failed."


# =============================================================================
# FILESYSTEM
# =============================================================================


class FileSystemError(GeneratorError):
    """
    Raised for filesystem related problems.
    """

    default_message = "Filesystem operation failed."


class FileReadError(FileSystemError):
    """
    Raised when a file cannot be read.
    """

    default_message = "Unable to read file."


class FileWriteError(FileSystemError):
    """
    Raised when a file cannot be written.
    """

    default_message = "Unable to write file."


class DirectoryCreationError(FileSystemError):
    """
    Raised when a directory cannot be created.
    """

    default_message = "Unable to create directory."


# =============================================================================
# JSON
# =============================================================================


class JSONParseError(GeneratorError):
    """
    Raised when JSON parsing fails.
    """

    default_message = "Unable to parse JSON."


# =============================================================================
# PROJECT MEMORY
# =============================================================================


class MemoryError(GeneratorError):
    """
    Raised when project memory operations fail.
    """

    default_message = "Project memory error."


# =============================================================================
# REVIEW
# =============================================================================


class ReviewError(GeneratorError):
    """
    Raised when code review fails.
    """

    default_message = "Review process failed."


# =============================================================================
# SECURITY
# =============================================================================


class SecurityError(GeneratorError):
    """
    Raised when a security issue is detected.
    """

    default_message = "Security validation failed."