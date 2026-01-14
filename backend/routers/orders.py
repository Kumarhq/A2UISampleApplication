"""
Orders Router
Handles order management and status tracking with A2UI
"""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import Optional
import asyncio

from models import get_db, Order, OrderStatus
from agents import AgentOrchestrator
from llm import LLMFactory
from config import get_llm_config
from a2ui import A2UIRenderer

router = APIRouter(prefix="/api/orders", tags=["orders"])


def get_orchestrator(db: Session = Depends(get_db)) -> AgentOrchestrator:
    """Dependency to get agent orchestrator"""
    config = get_llm_config()
    llm = LLMFactory.create(
        provider=config["provider"],
        api_key=config["api_key"],
        model=config["model"],
        base_url=config["base_url"],
    )
    return AgentOrchestrator(llm, db)


@router.get("/")
async def get_orders(
    status: Optional[str] = None,
    db: Session = Depends(get_db),
):
    """Get all orders, optionally filtered by status"""
    query = db.query(Order)

    if status:
        try:
            status_enum = OrderStatus(status)
            query = query.filter(Order.status == status_enum)
        except ValueError:
            pass

    orders = query.order_by(Order.created_at.desc()).all()
    return {"orders": [order.to_dict() for order in orders]}


@router.get("/{order_id}")
async def get_order(
    order_id: str,
    db: Session = Depends(get_db),
):
    """Get a specific order"""
    order = db.query(Order).filter(Order.id == order_id).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    return order.to_dict()


@router.get("/{order_id}/status/stream")
async def get_order_status_stream(
    order_id: str,
    db: Session = Depends(get_db),
):
    """
    Stream order status as A2UI components.

    Returns real-time status updates.
    """
    order = db.query(Order).filter(Order.id == order_id).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    renderer = A2UIRenderer()
    menu_item_name = order.menu_item.name if order.menu_item else "Your order"
    estimated = order.estimated_ready_time.strftime("%H:%M") if order.estimated_ready_time else "Soon"

    async def generate():
        async for chunk in renderer.render_order_status(
            surface_id=f"status_{order_id}",
            order_id=order_id,
            status=order.status.value.replace("_", " ").title(),
            progress=order.progress,
            item_name=menu_item_name,
            estimated_time=estimated,
            steps=order.get_status_steps(),
        ):
            yield chunk

    return StreamingResponse(
        generate(),
        media_type="application/x-ndjson",
    )


@router.post("/{order_id}/progress")
async def update_order_progress(
    order_id: str,
    progress: int,
    orchestrator: AgentOrchestrator = Depends(get_orchestrator),
):
    """
    Update order progress and stream A2UI status update.
    """
    async def generate():
        async for chunk in orchestrator.update_order_progress(order_id, progress):
            yield chunk

    return StreamingResponse(
        generate(),
        media_type="application/x-ndjson",
    )


@router.post("/{order_id}/deliver")
async def mark_order_delivered(
    order_id: str,
    orchestrator: AgentOrchestrator = Depends(get_orchestrator),
):
    """
    Mark order as delivered and stream final status.
    """
    async def generate():
        async for chunk in orchestrator.mark_order_delivered(order_id):
            yield chunk

    return StreamingResponse(
        generate(),
        media_type="application/x-ndjson",
    )


@router.post("/{order_id}/simulate")
async def simulate_order_progress(
    order_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """
    Simulate order progress for demo purposes.

    Progresses order through all stages automatically.
    """
    order = db.query(Order).filter(Order.id == order_id).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    async def simulate_progress():
        """Background task to simulate order progress"""
        from models.database import get_db_context
        from datetime import datetime

        stages = [
            (OrderStatus.PREPARING, 40, 2),
            (OrderStatus.PREPARING, 60, 3),
            (OrderStatus.READY, 80, 2),
            (OrderStatus.OUT_FOR_DELIVERY, 90, 2),
            (OrderStatus.DELIVERED, 100, 0),
        ]

        for status, progress, delay in stages:
            await asyncio.sleep(delay)

            with get_db_context() as db:
                order = db.query(Order).filter(Order.id == order_id).first()
                if order:
                    order.status = status
                    order.progress = progress

                    if status == OrderStatus.PREPARING and not order.preparing_at:
                        order.preparing_at = datetime.utcnow()
                    elif status == OrderStatus.READY:
                        order.ready_at = datetime.utcnow()
                    elif status == OrderStatus.DELIVERED:
                        order.delivered_at = datetime.utcnow()

    background_tasks.add_task(simulate_progress)

    return {
        "status": "simulation_started",
        "order_id": order_id,
        "message": "Order progress simulation started",
    }


@router.delete("/{order_id}")
async def cancel_order(
    order_id: str,
    db: Session = Depends(get_db),
):
    """Cancel an order"""
    order = db.query(Order).filter(Order.id == order_id).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    if order.status in [OrderStatus.DELIVERED, OrderStatus.OUT_FOR_DELIVERY]:
        raise HTTPException(
            status_code=400,
            detail="Cannot cancel order that is already delivered or out for delivery"
        )

    order.status = OrderStatus.CANCELLED
    db.commit()

    return {"status": "cancelled", "order_id": order_id}
