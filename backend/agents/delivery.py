"""
Delivery Agent
Manages order delivery and completion

Responsibilities:
- Track delivery status
- Mark orders as delivered
- Generate delivery confirmations
"""
import json
from datetime import datetime
from sqlalchemy.orm import Session
from .base import BaseAgent, AgentContext, AgentResponse
from llm import BaseLLM
from models import Order, OrderStatus


class DeliveryAgent(BaseAgent):
    """
    Agent responsible for delivery operations.
    Tracks and completes order delivery.
    """

    def __init__(self, llm: BaseLLM, db: Session):
        self.db = db
        super().__init__(llm, "DeliveryAgent")

    def _build_system_prompt(self) -> str:
        """Focused prompt for delivery status"""
        return """You are a delivery assistant for a South Indian restaurant.
Generate brief, friendly delivery status messages.

RESPOND ONLY WITH JSON:
{
    "message": "brief delivery status",
    "emoji": "relevant food emoji"
}

Keep messages warm, under 15 words. Use South Indian food context."""

    async def process(self, context: AgentContext) -> AgentResponse:
        """Process delivery status update"""
        if not context.order_id:
            return AgentResponse(
                agent_name=self.name,
                message="No order ID provided",
                data={"error": "missing_order_id"}
            )

        order = self.db.query(Order).filter(Order.id == context.order_id).first()

        if not order:
            return AgentResponse(
                agent_name=self.name,
                message="Order not found",
                data={"error": "order_not_found"}
            )

        # Update to out for delivery if ready
        if order.status == OrderStatus.READY:
            order.status = OrderStatus.OUT_FOR_DELIVERY
            order.progress = 90

        menu_item_name = order.menu_item.name if order.menu_item else "your order"

        # Get LLM message
        llm_response = await self._call_llm(
            user_message=f"Delivery update for: {menu_item_name}",
            max_tokens=50,
        )

        try:
            json_str = llm_response.strip()
            if "```" in json_str:
                json_str = json_str.split("```")[1].split("```")[0]
                if json_str.startswith("json"):
                    json_str = json_str[4:]
            delivery_data = json.loads(json_str)
        except json.JSONDecodeError:
            delivery_data = {
                "message": f"Your {menu_item_name} is on its way!",
                "emoji": "🍛"
            }

        self.db.commit()

        return AgentResponse(
            agent_name=self.name,
            message=delivery_data.get("message", "Your order is on the way!"),
            a2ui_surface_id=f"delivery_{order.id}",
            data={
                "order_id": order.id,
                "status": order.status.value,
                "progress": order.progress,
                "steps": order.get_status_steps(),
            },
        )

    async def mark_delivered(self, order_id: str) -> AgentResponse:
        """Mark order as delivered"""
        order = self.db.query(Order).filter(Order.id == order_id).first()

        if not order:
            return AgentResponse(
                agent_name=self.name,
                message="Order not found",
                data={"error": "order_not_found"}
            )

        order.status = OrderStatus.DELIVERED
        order.delivered_at = datetime.utcnow()
        order.progress = 100

        self.db.commit()

        menu_item_name = order.menu_item.name if order.menu_item else "Your order"

        # Get thank you message
        llm_response = await self._call_llm(
            user_message=f"Thank you message for delivered: {menu_item_name}",
            max_tokens=50,
        )

        try:
            json_str = llm_response.strip()
            if "```" in json_str:
                json_str = json_str.split("```")[1].split("```")[0]
                if json_str.startswith("json"):
                    json_str = json_str[4:]
            delivery_data = json.loads(json_str)
            message = delivery_data.get("message", f"Enjoy your {menu_item_name}!")
        except json.JSONDecodeError:
            message = f"Your {menu_item_name} has been delivered. Enjoy your meal!"

        return AgentResponse(
            agent_name=self.name,
            message=message,
            a2ui_surface_id=f"delivery_{order.id}",
            data={
                "order_id": order.id,
                "status": order.status.value,
                "progress": 100,
                "delivered_at": order.delivered_at.isoformat(),
                "steps": order.get_status_steps(),
            },
        )
