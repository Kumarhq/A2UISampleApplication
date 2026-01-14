"""
Kitchen Agent
Manages food preparation status and kitchen workflow

Responsibilities:
- Track preparation progress
- Update order status
- Estimate completion times
"""
import json
from datetime import datetime
from sqlalchemy.orm import Session
from .base import BaseAgent, AgentContext, AgentResponse
from llm import BaseLLM
from models import Order, OrderStatus


class KitchenAgent(BaseAgent):
    """
    Agent responsible for kitchen operations.
    Simulates and tracks food preparation progress.
    """

    def __init__(self, llm: BaseLLM, db: Session):
        self.db = db
        super().__init__(llm, "KitchenAgent")

    def _build_system_prompt(self) -> str:
        """Focused prompt for kitchen status updates"""
        return """You are a kitchen status assistant for a South Indian restaurant.
Generate brief, friendly status updates for food preparation.

RESPOND ONLY WITH JSON:
{
    "status_message": "brief cooking status",
    "progress_percent": 50,
    "current_step": "what's happening now"
}

Keep messages under 20 words. Be warm and appetizing in tone."""

    async def process(self, context: AgentContext) -> AgentResponse:
        """Process kitchen status update"""
        if not context.order_id:
            return AgentResponse(
                agent_name=self.name,
                message="No order ID provided",
                data={"error": "missing_order_id"}
            )

        # Get order
        order = self.db.query(Order).filter(Order.id == context.order_id).first()

        if not order:
            return AgentResponse(
                agent_name=self.name,
                message="Order not found",
                data={"error": "order_not_found"}
            )

        # Update order status
        if order.status == OrderStatus.CONFIRMED:
            order.status = OrderStatus.PREPARING
            order.preparing_at = datetime.utcnow()
            order.progress = 40

        # Get LLM to generate status message
        menu_item_name = order.menu_item.name if order.menu_item else "your dish"

        llm_response = await self._call_llm(
            user_message=f"Generate status for: {menu_item_name}, progress: {order.progress}%",
            max_tokens=100,
        )

        # Parse response
        try:
            json_str = llm_response.strip()
            if "```" in json_str:
                json_str = json_str.split("```")[1].split("```")[0]
                if json_str.startswith("json"):
                    json_str = json_str[4:]
            status_data = json.loads(json_str)
        except json.JSONDecodeError:
            status_data = {
                "status_message": f"Your {menu_item_name} is being prepared with care!",
                "progress_percent": order.progress,
                "current_step": "Preparing ingredients"
            }

        self.db.commit()

        return AgentResponse(
            agent_name=self.name,
            message=status_data.get("status_message", "Preparing your order..."),
            a2ui_surface_id=f"kitchen_{order.id}",
            data={
                "order_id": order.id,
                "status": order.status.value,
                "progress": order.progress,
                "current_step": status_data.get("current_step", "Cooking"),
                "steps": order.get_status_steps(),
            },
            next_agent="DeliveryAgent" if order.progress >= 80 else None,
        )

    async def update_progress(self, order_id: str, progress: int) -> AgentResponse:
        """Update order preparation progress"""
        order = self.db.query(Order).filter(Order.id == order_id).first()

        if not order:
            return AgentResponse(
                agent_name=self.name,
                message="Order not found",
                data={"error": "order_not_found"}
            )

        order.progress = min(progress, 100)

        # Update status based on progress
        if progress >= 80 and order.status == OrderStatus.PREPARING:
            order.status = OrderStatus.READY
            order.ready_at = datetime.utcnow()

        self.db.commit()

        return AgentResponse(
            agent_name=self.name,
            message=f"Order progress updated to {progress}%",
            a2ui_surface_id=f"kitchen_{order.id}",
            data={
                "order_id": order.id,
                "progress": order.progress,
                "status": order.status.value,
                "steps": order.get_status_steps(),
            },
        )

    async def mark_ready(self, order_id: str) -> AgentResponse:
        """Mark order as ready for pickup/delivery"""
        order = self.db.query(Order).filter(Order.id == order_id).first()

        if not order:
            return AgentResponse(
                agent_name=self.name,
                message="Order not found",
                data={"error": "order_not_found"}
            )

        order.status = OrderStatus.READY
        order.ready_at = datetime.utcnow()
        order.progress = 80

        self.db.commit()

        menu_item_name = order.menu_item.name if order.menu_item else "Your order"

        return AgentResponse(
            agent_name=self.name,
            message=f"{menu_item_name} is ready!",
            a2ui_surface_id=f"kitchen_{order.id}",
            data={
                "order_id": order.id,
                "status": order.status.value,
                "progress": order.progress,
                "steps": order.get_status_steps(),
            },
            next_agent="DeliveryAgent",
        )
