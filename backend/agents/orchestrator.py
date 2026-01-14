"""
Agent Orchestrator
Coordinates multiple agents for efficient request processing

Responsibilities:
- Route requests to appropriate agents
- Chain agent responses when needed
- Minimize token usage through focused routing
"""
from typing import AsyncIterator, Optional
from sqlalchemy.orm import Session
from .base import AgentContext, AgentResponse
from .order import OrderAgent
from .kitchen import KitchenAgent
from .delivery import DeliveryAgent
from .image import ImageAgent
from llm import BaseLLM, LLMMessage
from a2ui import A2UIRenderer


class AgentOrchestrator:
    """
    Orchestrates multi-agent workflow for the restaurant.

    Agent routing:
    - Order requests -> OrderAgent -> KitchenAgent -> DeliveryAgent
    - Status queries -> Appropriate status agent
    - Menu requests -> OrderAgent (menu retrieval)
    """

    def __init__(self, llm: BaseLLM, db: Session):
        self.llm = llm
        self.db = db

        # Initialize agents
        self.order_agent = OrderAgent(llm, db)
        self.kitchen_agent = KitchenAgent(llm, db)
        self.delivery_agent = DeliveryAgent(llm, db)
        self.image_agent = ImageAgent(llm)

        self.a2ui_renderer = A2UIRenderer()

        # Router prompt (minimal tokens)
        self._router_prompt = """Route user message to agent. Respond with ONE word only:
- "order" - wants to order food
- "menu" - wants to see menu
- "status" - asks about order status
- "help" - needs assistance

User message: {message}
Agent:"""

    async def route_request(self, message: str) -> str:
        """Route request to appropriate agent using minimal LLM call"""
        # Simple keyword matching first (no LLM needed)
        message_lower = message.lower()

        if any(word in message_lower for word in ["menu", "show", "list", "what do you have", "options"]):
            return "menu"

        if any(word in message_lower for word in ["status", "where", "track", "order status", "how long"]):
            return "status"

        if any(word in message_lower for word in ["help", "assist", "support"]):
            return "help"

        if any(word in message_lower for word in ["order", "want", "give me", "i'd like", "can i get", "please"]):
            return "order"

        # Fall back to LLM routing only if needed
        messages = [
            LLMMessage(role="user", content=self._router_prompt.format(message=message))
        ]

        response = await self.llm.generate(
            messages=messages,
            temperature=0.1,
            max_tokens=10,
        )

        route = response.content.strip().lower()

        # Validate route
        valid_routes = ["order", "menu", "status", "help"]
        return route if route in valid_routes else "order"

    async def process_message(
        self,
        session_id: str,
        message: str,
        order_id: Optional[str] = None,
    ) -> AgentResponse:
        """Process a user message and return agent response"""
        # Route to appropriate agent
        route = await self.route_request(message)

        context = AgentContext(
            session_id=session_id,
            user_message=message,
            order_id=order_id,
        )

        if route == "menu":
            # Return menu list
            menu_items = await self.order_agent.get_menu()
            return AgentResponse(
                agent_name="OrderAgent",
                message="Here's our South Indian menu! What would you like to order?",
                a2ui_surface_id="menu_surface",
                data={"menu_items": menu_items},
            )

        elif route == "order":
            # Process order
            return await self.order_agent.process(context)

        elif route == "status":
            if order_id:
                context.order_id = order_id
                return await self.kitchen_agent.process(context)
            return AgentResponse(
                agent_name="System",
                message="Please provide your order ID to check status.",
                data={"error": "missing_order_id"},
            )

        else:  # help
            return AgentResponse(
                agent_name="System",
                message="Welcome to our South Indian Restaurant! You can:\n- View our menu\n- Order delicious dishes like Masala Dosa, Idli, etc.\n- Track your order status",
                data={"type": "help"},
            )

    async def process_with_a2ui(
        self,
        session_id: str,
        message: str,
        order_id: Optional[str] = None,
    ) -> AsyncIterator[str]:
        """Process message and stream A2UI responses"""
        response = await self.process_message(session_id, message, order_id)

        # Generate A2UI based on response type
        if response.data and "menu_items" in response.data:
            # Render menu
            async for chunk in self.a2ui_renderer.render_menu_list(
                surface_id="menu_surface",
                items=response.data["menu_items"],
            ):
                yield chunk

        elif response.data and "order_id" in response.data:
            # Render order confirmation
            order_data = response.data
            async for chunk in self.a2ui_renderer.render_menu_item(
                surface_id=f"order_{order_data['order_id']}",
                item_id=order_data["order_id"],
                name=order_data["menu_item"]["name"],
                description=order_data["menu_item"]["description"],
                price=order_data["total_price"],
                image_url=order_data["menu_item"]["image_url"],
                category=order_data["menu_item"]["category"],
            ):
                yield chunk

        # Always yield the text response
        async for chunk in self.a2ui_renderer.render_chat_message(
            surface_id="chat_surface",
            message_id=f"msg_{session_id}",
            role="assistant",
            content=response.message,
        ):
            yield chunk

    async def update_order_progress(
        self,
        order_id: str,
        progress: int,
    ) -> AsyncIterator[str]:
        """Update order progress and stream A2UI status"""
        response = await self.kitchen_agent.update_progress(order_id, progress)

        if response.data and "steps" in response.data:
            # Get order details
            from models import Order
            order = self.db.query(Order).filter(Order.id == order_id).first()

            if order:
                menu_item_name = order.menu_item.name if order.menu_item else "Your order"
                estimated = order.estimated_ready_time.strftime("%H:%M") if order.estimated_ready_time else "Soon"

                async for chunk in self.a2ui_renderer.render_order_status(
                    surface_id=f"status_{order_id}",
                    order_id=order_id,
                    status=response.data["status"],
                    progress=response.data["progress"],
                    item_name=menu_item_name,
                    estimated_time=estimated,
                    steps=response.data["steps"],
                ):
                    yield chunk

    async def mark_order_delivered(self, order_id: str) -> AsyncIterator[str]:
        """Mark order as delivered and stream final status"""
        response = await self.delivery_agent.mark_delivered(order_id)

        if response.data and "steps" in response.data:
            from models import Order
            order = self.db.query(Order).filter(Order.id == order_id).first()

            if order:
                menu_item_name = order.menu_item.name if order.menu_item else "Your order"

                async for chunk in self.a2ui_renderer.render_order_status(
                    surface_id=f"status_{order_id}",
                    order_id=order_id,
                    status="Delivered",
                    progress=100,
                    item_name=menu_item_name,
                    estimated_time="Delivered",
                    steps=response.data["steps"],
                ):
                    yield chunk

        # Yield completion message
        async for chunk in self.a2ui_renderer.render_chat_message(
            surface_id="chat_surface",
            message_id=f"delivered_{order_id}",
            role="assistant",
            content=response.message,
        ):
            yield chunk
