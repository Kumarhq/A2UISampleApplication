"""
Base Agent Class
Foundation for all specialized agents in the restaurant system

Design principles:
- Minimal token usage through focused prompts
- Single responsibility per agent
- A2UI component generation
"""
from abc import ABC, abstractmethod
from typing import Optional, AsyncIterator
from pydantic import BaseModel
from llm import BaseLLM, LLMMessage


class AgentContext(BaseModel):
    """Context passed between agents"""
    session_id: str
    user_message: Optional[str] = None
    order_id: Optional[str] = None
    menu_item_id: Optional[str] = None
    current_status: Optional[str] = None
    additional_data: Optional[dict] = None


class AgentResponse(BaseModel):
    """Response from an agent"""
    agent_name: str
    message: str
    a2ui_surface_id: Optional[str] = None
    data: Optional[dict] = None
    next_agent: Optional[str] = None  # For agent chaining


class BaseAgent(ABC):
    """
    Abstract base class for restaurant agents.

    Each agent has:
    - A specific role/responsibility
    - A focused system prompt (minimal tokens)
    - Ability to generate A2UI components
    """

    def __init__(self, llm: BaseLLM, name: str):
        self.llm = llm
        self.name = name
        self._system_prompt = self._build_system_prompt()

    @abstractmethod
    def _build_system_prompt(self) -> str:
        """
        Build the system prompt for this agent.
        Should be focused and minimal to reduce token usage.
        """
        pass

    @abstractmethod
    async def process(self, context: AgentContext) -> AgentResponse:
        """
        Process a request and return a response.

        Args:
            context: AgentContext with request details

        Returns:
            AgentResponse with results
        """
        pass

    async def _call_llm(
        self,
        user_message: str,
        temperature: float = 0.6,
        max_tokens: int = 500,  # Keep responses short
    ) -> str:
        """
        Make a focused LLM call with minimal tokens.
        """
        messages = [
            LLMMessage(role="system", content=self._system_prompt),
            LLMMessage(role="user", content=user_message),
        ]

        response = await self.llm.generate(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        return response.content

    async def _call_llm_stream(
        self,
        user_message: str,
        temperature: float = 0.6,
        max_tokens: int = 500,
    ) -> AsyncIterator[str]:
        """
        Stream LLM response for real-time UI updates.
        """
        messages = [
            LLMMessage(role="system", content=self._system_prompt),
            LLMMessage(role="user", content=user_message),
        ]

        async for chunk in self.llm.generate_stream(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        ):
            yield chunk
