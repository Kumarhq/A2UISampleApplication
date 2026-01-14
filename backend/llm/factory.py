"""
LLM Factory - Creates LLM instances based on configuration
Allows easy swapping between different providers
"""
from typing import Optional
from .base import BaseLLM
from .kimi import KimiK2LLM
from .openai_llm import OpenAILLM
from .mock import MockLLM


class LLMFactory:
    """
    Factory for creating LLM instances.

    Supported providers:
    - kimi: Kimi K2 from Moonshot AI
    - openai: OpenAI GPT models
    - anthropic: Claude models (can be added)
    - local: Local models via Ollama (can be added)
    """

    _providers = {
        "kimi": KimiK2LLM,
        "openai": OpenAILLM,
        "mock": MockLLM,
    }

    @classmethod
    def create(
        cls,
        provider: str,
        api_key: str,
        model: Optional[str] = None,
        base_url: Optional[str] = None
    ) -> BaseLLM:
        """
        Create an LLM instance based on provider.

        Args:
            provider: LLM provider name ("kimi", "openai", etc.)
            api_key: API key for the provider
            model: Optional model name override
            base_url: Optional base URL override

        Returns:
            BaseLLM instance

        Raises:
            ValueError: If provider is not supported
        """
        provider = provider.lower()

        if provider not in cls._providers:
            available = ", ".join(cls._providers.keys())
            raise ValueError(
                f"Unknown LLM provider: {provider}. "
                f"Available providers: {available}"
            )

        llm_class = cls._providers[provider]
        return llm_class(api_key=api_key, model=model, base_url=base_url)

    @classmethod
    def register_provider(cls, name: str, llm_class: type):
        """
        Register a new LLM provider.

        Args:
            name: Provider name
            llm_class: LLM class implementing BaseLLM
        """
        cls._providers[name.lower()] = llm_class

    @classmethod
    def available_providers(cls) -> list[str]:
        """Get list of available providers"""
        return list(cls._providers.keys())
