"""
Order Agent
Handles customer order processing and menu item identification

Responsibilities:
- Parse customer dish requests
- Match to menu items
- Create order records
"""
import json
from typing import Optional
from sqlalchemy.orm import Session
from .base import BaseAgent, AgentContext, AgentResponse
from llm import BaseLLM, LLMMessage
from models import MenuItem, Order, OrderStatus
from datetime import datetime, timedelta


class OrderAgent(BaseAgent):
    """
    Agent responsible for processing customer orders.
    Uses minimal prompts to identify dishes and create orders.
    """

    def __init__(self, llm: BaseLLM, db: Session):
        self.db = db
        super().__init__(llm, "OrderAgent")

    def _build_system_prompt(self) -> str:
        """Focused prompt for order processing"""
        return """You are a South Indian restaurant order assistant.
Your task: Identify the dish from customer message and extract order details.

RESPOND ONLY WITH JSON:
{
    "dish_name": "identified dish name",
    "quantity": 1,
    "confidence": "high/medium/low",
    "special_requests": "any special requests or null"
}

South Indian menu items: Masala Dosa, Plain Dosa, Ghee Roast Dosa, Idli Sambar, Medu Vada, Uttapam, Curd Rice, Sambar Rice, Rasam, Filter Coffee, Mango Lassi, Pongal.

Be concise. Output JSON only."""

    async def process(self, context: AgentContext) -> AgentResponse:
        """Process customer order request"""
        if not context.user_message:
            return AgentResponse(
                agent_name=self.name,
                message="No order message provided",
                data={"error": "missing_message"}
            )

        # Call LLM to parse order
        llm_response = await self._call_llm(
            user_message=f"Customer says: {context.user_message}",
            max_tokens=200,
        )

        # Parse LLM response
        try:
            # Clean response - extract JSON
            json_str = llm_response.strip()
            if "```json" in json_str:
                json_str = json_str.split("```json")[1].split("```")[0]
            elif "```" in json_str:
                json_str = json_str.split("```")[1].split("```")[0]

            order_data = json.loads(json_str)
        except json.JSONDecodeError:
            # Fallback: try to extract dish name directly
            order_data = {
                "dish_name": context.user_message,
                "quantity": 1,
                "confidence": "low",
            }

        # Find matching menu item
        menu_item = self._find_menu_item(order_data.get("dish_name", ""))

        if not menu_item:
            return AgentResponse(
                agent_name=self.name,
                message=f"Sorry, I couldn't find '{order_data.get('dish_name')}' on our menu. Would you like to see our menu?",
                data={"error": "item_not_found", "parsed": order_data}
            )

        # Create order
        quantity = order_data.get("quantity", 1)
        order = Order(
            customer_message=context.user_message,
            menu_item_id=menu_item.id,
            quantity=quantity,
            total_price=menu_item.price * quantity,
            status=OrderStatus.CONFIRMED,
            progress=20,
            confirmed_at=datetime.utcnow(),
            estimated_ready_time=datetime.utcnow() + timedelta(minutes=menu_item.prep_time_minutes),
            notes=order_data.get("special_requests"),
        )

        self.db.add(order)
        self.db.commit()
        self.db.refresh(order)

        return AgentResponse(
            agent_name=self.name,
            message=f"Order confirmed! Your {menu_item.name} will be ready in approximately {menu_item.prep_time_minutes} minutes.",
            a2ui_surface_id=f"order_{order.id}",
            data={
                "order_id": order.id,
                "menu_item": menu_item.to_dict(),
                "quantity": quantity,
                "total_price": order.total_price,
                "estimated_time": menu_item.prep_time_minutes,
                "status": order.status.value,
            },
            next_agent="KitchenAgent",
        )

    def _find_menu_item(self, dish_name: str) -> Optional[MenuItem]:
        """Find menu item by name (fuzzy match)"""
        dish_name_lower = dish_name.lower()

        # Try exact match first
        item = self.db.query(MenuItem).filter(
            MenuItem.name.ilike(f"%{dish_name}%")
        ).first()

        if item:
            return item

        # Try keyword matching
        keywords = dish_name_lower.split()
        for keyword in keywords:
            if len(keyword) > 3:  # Skip short words
                item = self.db.query(MenuItem).filter(
                    MenuItem.name.ilike(f"%{keyword}%")
                ).first()
                if item:
                    return item

        return None

    async def get_menu(self) -> list[dict]:
        """Get all available menu items"""
        items = self.db.query(MenuItem).filter(
            MenuItem.is_available == True
        ).all()
        return [item.to_dict() for item in items]
