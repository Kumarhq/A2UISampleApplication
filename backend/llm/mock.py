"""
Mock LLM Provider
Returns pre-built responses for demo/testing without external API calls
Fully supports A2UI protocol responses
"""
import json
import asyncio
from typing import AsyncIterator, Optional
from .base import BaseLLM, LLMMessage, LLMResponse


class MockLLM(BaseLLM):
    """
    Mock LLM that returns intelligent responses without external API calls.
    Uses pattern matching to simulate LLM behavior for the restaurant app.
    """

    # Menu item keywords for dish identification
    MENU_ITEMS = {
        "masala dosa": "Masala Dosa",
        "dosa": "Masala Dosa",
        "plain dosa": "Plain Dosa",
        "ghee roast": "Ghee Roast Dosa",
        "ghee dosa": "Ghee Roast Dosa",
        "idli": "Idli Sambar",
        "idly": "Idli Sambar",
        "vada": "Medu Vada",
        "medu vada": "Medu Vada",
        "uttapam": "Uttapam",
        "curd rice": "Curd Rice",
        "sambar rice": "Sambar Rice",
        "rasam": "Rasam",
        "coffee": "Filter Coffee",
        "filter coffee": "Filter Coffee",
        "lassi": "Mango Lassi",
        "mango lassi": "Mango Lassi",
        "pongal": "Pongal",
    }

    def __init__(
        self,
        api_key: str = "mock",
        model: str = "mock-llm-v1",
        base_url: Optional[str] = None
    ):
        super().__init__(api_key, model, base_url)

    def _identify_dish(self, message: str) -> dict:
        """Identify dish from user message"""
        message_lower = message.lower()

        # Check for menu item matches
        for keyword, dish_name in self.MENU_ITEMS.items():
            if keyword in message_lower:
                return {
                    "dish_name": dish_name,
                    "quantity": 1,
                    "confidence": "high",
                    "special_requests": None
                }

        # Default response if no match
        return {
            "dish_name": "Masala Dosa",
            "quantity": 1,
            "confidence": "low",
            "special_requests": None
        }

    def _route_request(self, message: str) -> str:
        """Route request to appropriate agent"""
        message_lower = message.lower()

        if any(word in message_lower for word in ["menu", "show", "list", "what do you have"]):
            return "menu"
        if any(word in message_lower for word in ["status", "where", "track"]):
            return "status"
        if any(word in message_lower for word in ["help", "assist"]):
            return "help"
        return "order"

    async def generate(
        self,
        messages: list[LLMMessage],
        temperature: float = 0.6,
        max_tokens: int = 2048,
    ) -> LLMResponse:
        """Generate a mock response based on message content"""
        # Get the last user message
        user_message = ""
        for msg in reversed(messages):
            if msg.role == "user":
                user_message = msg.content
                break

        # Check if this is a routing request
        if "Route user message to agent" in user_message or "Agent:" in user_message:
            route = self._route_request(user_message)
            return LLMResponse(
                content=route,
                model=self.model,
                usage={"prompt_tokens": 10, "completion_tokens": 1}
            )

        # Check if this is an order parsing request
        if "Customer says:" in user_message or "RESPOND ONLY WITH JSON" in str(messages):
            dish_data = self._identify_dish(user_message)
            return LLMResponse(
                content=json.dumps(dish_data),
                model=self.model,
                usage={"prompt_tokens": 50, "completion_tokens": 30}
            )

        # Default response
        return LLMResponse(
            content="I'd be happy to help you with your order. Would you like to see our menu?",
            model=self.model,
            usage={"prompt_tokens": 20, "completion_tokens": 15}
        )

    async def generate_stream(
        self,
        messages: list[LLMMessage],
        temperature: float = 0.6,
        max_tokens: int = 2048,
    ) -> AsyncIterator[str]:
        """Generate streaming response"""
        response = await self.generate(messages, temperature, max_tokens)

        # Simulate streaming by yielding chunks
        words = response.content.split()
        for word in words:
            yield word + " "
            await asyncio.sleep(0.05)  # Simulate network delay

    async def generate_with_tools(
        self,
        messages: list[LLMMessage],
        tools: list[dict],
        temperature: float = 0.6,
    ) -> dict:
        """Generate response with tool calling support"""
        response = await self.generate(messages, temperature)

        return {
            "content": response.content,
            "tool_calls": [],  # No tool calls in mock mode
            "model": self.model,
        }
