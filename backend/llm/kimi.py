"""
Kimi K2 LLM Implementation
Moonshot AI's Kimi K2 model with OpenAI-compatible API
"""
from typing import AsyncIterator, Optional
from openai import AsyncOpenAI
from .base import BaseLLM, LLMMessage, LLMResponse


class KimiK2LLM(BaseLLM):
    """
    Kimi K2 implementation using OpenAI-compatible API.

    Kimi K2 is a mixture-of-experts (MoE) model with:
    - 1 trillion total parameters
    - 32 billion activated parameters
    - 128K token context length
    """

    DEFAULT_BASE_URL = "https://api.moonshot.cn/v1"
    DEFAULT_MODEL = "moonshot-v1-128k"  # Kimi K2 model identifier

    def __init__(
        self,
        api_key: str,
        model: Optional[str] = None,
        base_url: Optional[str] = None
    ):
        super().__init__(
            api_key=api_key,
            model=model or self.DEFAULT_MODEL,
            base_url=base_url or self.DEFAULT_BASE_URL
        )
        self.client = AsyncOpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )

    async def generate(
        self,
        messages: list[LLMMessage],
        temperature: float = 0.6,
        max_tokens: int = 2048,
    ) -> LLMResponse:
        """Generate a response from Kimi K2"""
        formatted_messages = [
            {"role": msg.role, "content": msg.content}
            for msg in messages
        ]

        response = await self.client.chat.completions.create(
            model=self.model,
            messages=formatted_messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        return LLMResponse(
            content=response.choices[0].message.content,
            model=response.model,
            usage={
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens,
            } if response.usage else None
        )

    async def generate_stream(
        self,
        messages: list[LLMMessage],
        temperature: float = 0.6,
        max_tokens: int = 2048,
    ) -> AsyncIterator[str]:
        """Generate a streaming response from Kimi K2"""
        formatted_messages = [
            {"role": msg.role, "content": msg.content}
            for msg in messages
        ]

        stream = await self.client.chat.completions.create(
            model=self.model,
            messages=formatted_messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True,
        )

        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    async def generate_with_tools(
        self,
        messages: list[LLMMessage],
        tools: list[dict],
        temperature: float = 0.6,
    ) -> dict:
        """Generate a response with tool calling from Kimi K2"""
        formatted_messages = [
            {"role": msg.role, "content": msg.content}
            for msg in messages
        ]

        response = await self.client.chat.completions.create(
            model=self.model,
            messages=formatted_messages,
            tools=tools,
            tool_choice="auto",
            temperature=temperature,
        )

        message = response.choices[0].message
        result = {
            "content": message.content,
            "tool_calls": None,
            "model": response.model,
        }

        if message.tool_calls:
            result["tool_calls"] = [
                {
                    "id": tc.id,
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments,
                    }
                }
                for tc in message.tool_calls
            ]

        return result
