"""
generator/llm/openrouter.py

OpenRouter provider implementation.

Responsibilities
----------------
- Authenticate with OpenRouter
- Convert ChatRequest -> HTTP request
- Convert HTTP response -> ChatResponse
- Raise provider-specific exceptions

This module should NOT:
- build prompts
- retry requests
- repair JSON
- manage project memory
"""

from __future__ import annotations

from typing import Any

import requests
from requests import Session
from requests.exceptions import RequestException

from generator.config.settings import get_settings
from generator.core.logger import get_logger
from generator.exceptions import (
    APIConnectionError,
    APITimeoutError,
    AuthenticationError,
    InvalidResponseError,
    RateLimitError,
)
from generator.llm.base import (
    BaseLLMProvider,
    ChatMessage,
    ChatRequest,
    ChatResponse,
    MessageRole,
    TokenUsage,
)
from generator.utils.retry import retry

logger = get_logger(__name__)


class OpenRouterProvider(BaseLLMProvider):
    """
    OpenRouter implementation of the provider interface.
    """

    def __init__(self) -> None:

        settings = get_settings()

        super().__init__(
            model=settings.openrouter_model,
            timeout=settings.timeout,
        )

        self._settings = settings

        self._session = Session()

        self._base_url = str(settings.openrouter_base_url).rstrip("/")

    # ------------------------------------------------------------------
    # Provider Information
    # ------------------------------------------------------------------

    @property
    def provider_name(self) -> str:
        return "openrouter"

    @property
    def supports_streaming(self) -> bool:
        return True

    @property
    def supports_tools(self) -> bool:
        return True

    # ------------------------------------------------------------------
    # Internal Helpers
    # ------------------------------------------------------------------

    @property
    def _headers(self) -> dict[str, str]:

        return {
            "Authorization": (
                f"Bearer {self._settings.openrouter_api_key.get_secret_value()}"
            ),
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost",
            "X-Title": "AI Backend Project Generator",
        }

    @staticmethod
    def _serialize_messages(
        messages: list[ChatMessage],
    ) -> list[dict[str, str]]:

        return [
            {
                "role": message.role.value,
                "content": message.content,
            }
            for message in messages
        ]

    # ------------------------------------------------------------------
    # API
    # ------------------------------------------------------------------

    @retry(
        exceptions=(RequestException,),
        max_attempts=5,
    )
    def chat(
        self,
        request: ChatRequest,
    ) -> ChatResponse:

        payload = {
            "model": request.model,
            "messages": self._serialize_messages(
                request.messages,
            ),
            "temperature": request.temperature,
            "max_tokens": request.max_tokens,
        }

        try:
            response = self._session.post(
                f"{self._base_url}/chat/completions",
                headers=self._headers,
                json=payload,
                timeout=self.timeout,
            )

        except requests.Timeout as exc:
            raise APITimeoutError(str(exc)) from exc

        except RequestException as exc:
            raise APIConnectionError(str(exc)) from exc

        if response.status_code == 401:
            raise AuthenticationError()

        if response.status_code == 429:
            raise RateLimitError()

        if response.status_code >= 400:
            raise InvalidResponseError(response.text)

        data: dict[str, Any] = response.json()

        try:
            choice = data["choices"][0]

            message = choice["message"]

            usage_data = data.get("usage", {})

            usage = TokenUsage(
                prompt_tokens=usage_data.get(
                    "prompt_tokens",
                    0,
                ),
                completion_tokens=usage_data.get(
                    "completion_tokens",
                    0,
                ),
                total_tokens=usage_data.get(
                    "total_tokens",
                    0,
                ),
            )

            return ChatResponse(
                content=message["content"],
                model=data.get("model", request.model),
                finish_reason=choice.get(
                    "finish_reason",
                ),
                usage=usage,
                raw_response=data,
            )

        except Exception as exc:
            raise InvalidResponseError("Invalid OpenRouter response.") from exc

    # ------------------------------------------------------------------
    # Health Check
    # ------------------------------------------------------------------

    def health_check(self) -> bool:

        try:
            self.chat(
                ChatRequest(
                    model=self.model,
                    messages=[
                        ChatMessage(
                            role=MessageRole.USER,
                            content="Hello",
                        )
                    ],
                    max_tokens=1,
                )
            )

            return True

        except Exception:
            return False

    # ------------------------------------------------------------------
    # Models
    # ------------------------------------------------------------------

    def list_models(self) -> list[str]:
        """
        Placeholder.

        In Phase 2 this will query the OpenRouter models endpoint.
        """

        return [
            self.model,
        ]
