"""
LLM Abstraction Layer - Base Interface
Allows easy swapping between different LLM providers (Kimi K2, OpenAI, Anthropic, etc.)
"""
from abc import ABC, abstractmethod
from typing import AsyncIterator, Optional
from pydantic import BaseModel


class LLMMessage(BaseModel):
    """Standard message format for LLM interactions"""
    role: str  # "system", "user", "assistant"
    content: str


class LLMResponse(BaseModel):
    """Standard response format from LLM"""
    content: str
    model: str
    usage: Optional[dict] = None


class BaseLLM(ABC):
    """
    Abstract base class for LLM providers.
    Implement this interface to add support for new LLM providers.
    """

    def __init__(self, api_key: str, model: str, base_url: Optional[str] = None):
        self.api_key = api_key
        self.model = model
        self.base_url = base_url

    @abstractmethod
    async def generate(
        self,
        messages: list[LLMMessage],
        temperature: float = 0.6,
        max_tokens: int = 2048,
    ) -> LLMResponse:
        """
        Generate a response from the LLM.

        Args:
            messages: List of messages in the conversation
            temperature: Sampling temperature (0.0-1.0)
            max_tokens: Maximum tokens to generate

        Returns:
            LLMResponse with the generated content
        """
        pass

    @abstractmethod
    async def generate_stream(
        self,
        messages: list[LLMMessage],
        temperature: float = 0.6,
        max_tokens: int = 2048,
    ) -> AsyncIterator[str]:
        """
        Generate a streaming response from the LLM.

        Args:
            messages: List of messages in the conversation
            temperature: Sampling temperature (0.0-1.0)
            max_tokens: Maximum tokens to generate

        Yields:
            String chunks of the response
        """
        pass

    @abstractmethod
    async def generate_with_tools(
        self,
        messages: list[LLMMessage],
        tools: list[dict],
        temperature: float = 0.6,
    ) -> dict:
        """
        Generate a response with tool/function calling support.

        Args:
            messages: List of messages in the conversation
            tools: List of tool definitions
            temperature: Sampling temperature

        Returns:
            Dictionary with response and any tool calls
        """
        pass
