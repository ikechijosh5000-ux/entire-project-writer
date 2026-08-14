"""
generator/llm/factory.py

LLM Provider Factory.

This module is responsible for creating and managing LLM provider
instances.

The rest of the application should NEVER instantiate provider classes
directly.

Example
-------
provider = LLMFactory.create()

response = provider.chat(request)
"""

from __future__ import annotations

from typing import Final

from generator.config.settings import get_settings
from generator.exceptions import ConfigurationError
from generator.llm.base import LLMProvider
from generator.llm.openrouter import OpenRouterProvider


class LLMFactory:
    """
    Factory for creating LLM providers.

    This class centralizes provider selection so that the rest of the
    application remains provider-independent.
    """

    _SUPPORTED_PROVIDERS: Final[dict[str, type[LLMProvider]]] = {
        "openrouter": OpenRouterProvider,
        # Future providers:
        # "openai": OpenAIProvider,
        # "anthropic": AnthropicProvider,
        # "groq": GroqProvider,
        # "google": GeminiProvider,
        # "ollama": OllamaProvider,
    }

    @classmethod
    def create(
        cls,
        provider: str | None = None,
    ) -> LLMProvider:
        """
        Create an LLM provider instance.

        Parameters
        ----------
        provider:
            Provider name.
            If omitted, the default provider from settings is used.

        Returns
        -------
        LLMProvider

        Raises
        ------
        ConfigurationError
            If the provider is not supported.
        """

        settings = get_settings()

        provider_name = (provider or settings.default_provider).lower()

        provider_class = cls._SUPPORTED_PROVIDERS.get(provider_name)

        if provider_class is None:
            supported = ", ".join(sorted(cls._SUPPORTED_PROVIDERS))

            raise ConfigurationError(
                (
                    f"Unsupported LLM provider: "
                    f"'{provider_name}'. "
                    f"Supported providers: {supported}"
                )
            )

        return provider_class()

    @classmethod
    def supported_providers(cls) -> list[str]:
        """
        Return supported provider names.
        """

        return sorted(cls._SUPPORTED_PROVIDERS.keys())

    @classmethod
    def register_provider(
        cls,
        name: str,
        provider_class: type[LLMProvider],
    ) -> None:
        """
        Register a new provider.

        This enables plugins and third-party providers without modifying
        the factory source code.
        """

        cls._SUPPORTED_PROVIDERS[name.lower()] = provider_class

    @classmethod
    def unregister_provider(
        cls,
        name: str,
    ) -> None:
        """
        Remove a provider.

        Mainly useful for testing or plugins.
        """

        cls._SUPPORTED_PROVIDERS.pop(
            name.lower(),
            None,
        )
