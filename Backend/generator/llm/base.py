"""
generator/llm/base.py

Abstract base classes and data models for Large Language Model (LLM)
providers.

All providers (OpenRouter, OpenAI, Anthropic, Groq, Gemini, Ollama, etc.)
must implement the LLMProvider interface defined in this module.

The rest of the application MUST communicate only through this interface.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


# =============================================================================
# ENUMS
# =============================================================================


class MessageRole(StrEnum):
    """
    Valid chat message roles.
    """

    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"


# =============================================================================
# CHAT MESSAGE
# =============================================================================


class ChatMessage(BaseModel):
    """
    Represents a single chat message.
    """

    model_config = ConfigDict(
        frozen=True,
    )

    role: MessageRole

    content: str


# =============================================================================
# CHAT REQUEST
# =============================================================================


class ChatRequest(BaseModel):
    """
    Represents a provider-independent chat request.
    """

    model: str

    messages: list[ChatMessage]

    temperature: float = Field(
        default=0.2,
        ge=0,
        le=2,
    )

    max_tokens: int = Field(
        default=32768,
        gt=0,
    )


# =============================================================================
# TOKEN USAGE
# =============================================================================


class TokenUsage(BaseModel):
    """
    Token usage statistics.
    """

    prompt_tokens: int = 0

    completion_tokens: int = 0

    total_tokens: int = 0


# =============================================================================
# CHAT RESPONSE
# =============================================================================


class ChatResponse(BaseModel):
    """
    Provider-independent response object.
    """

    content: str

    model: str

    finish_reason: str | None = None

    usage: TokenUsage = Field(
        default_factory=TokenUsage,
    )

    raw_response: dict[str, Any] = Field(
        default_factory=dict,
    )


# =============================================================================
# PROVIDER INTERFACE
# =============================================================================


class LLMProvider(ABC):
    """
    Abstract base class for all LLM providers.
    """

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """
        Return provider name.
        """

    @property
    @abstractmethod
    def supports_streaming(self) -> bool:
        """
        Whether the provider supports streaming.
        """

    @property
    @abstractmethod
    def supports_tools(self) -> bool:
        """
        Whether the provider supports tool calling.
        """

    @abstractmethod
    def chat(
        self,
        request: ChatRequest,
    ) -> ChatResponse:
        """
        Execute a chat completion request.
        """

    @abstractmethod
    def health_check(self) -> bool:
        """
        Verify provider availability.
        """

    @abstractmethod
    def list_models(self) -> list[str]:
        """
        Return supported models.
        """


# =============================================================================
# BASE IMPLEMENTATION
# =============================================================================


class BaseLLMProvider(LLMProvider):
    """
    Base implementation shared by all providers.

    Provider-specific implementations should inherit from this class.
    """

    def __init__(
        self,
        model: str,
        timeout: int = 300,
    ) -> None:
        self._model = model
        self._timeout = timeout

    @property
    def model(self) -> str:
        """
        Current model.
        """
        return self._model

    @property
    def timeout(self) -> int:
        """
        Request timeout.
        """
        return self._timeout
