"""
Chat Router
Handles A2UI streaming chat interactions
"""
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import Optional
import json
import uuid

from models import get_db
from agents import AgentOrchestrator
from llm import LLMFactory
from config import get_llm_config
from a2ui import UserAction

router = APIRouter(prefix="/api/chat", tags=["chat"])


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


@router.get("/stream")
async def chat_stream(
    message: str = Query(..., description="User message"),
    session_id: Optional[str] = Query(None, description="Session ID"),
    order_id: Optional[str] = Query(None, description="Current order ID"),
    orchestrator: AgentOrchestrator = Depends(get_orchestrator),
):
    """
    Stream A2UI responses for a chat message.

    Returns JSONL stream of A2UI messages:
    - surfaceUpdate: Component definitions
    - dataModelUpdate: Dynamic data
    - beginRendering: Render trigger
    """
    if not session_id:
        session_id = str(uuid.uuid4())

    async def generate():
        async for chunk in orchestrator.process_with_a2ui(
            session_id=session_id,
            message=message,
            order_id=order_id,
        ):
            yield chunk

    return StreamingResponse(
        generate(),
        media_type="application/x-ndjson",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Session-ID": session_id,
        },
    )


@router.post("/action")
async def handle_action(
    action: UserAction,
    orchestrator: AgentOrchestrator = Depends(get_orchestrator),
):
    """
    Handle user action from A2UI component.

    Processes button clicks, form submissions, etc.
    """
    # Parse action type
    action_parts = action.action.split(":")
    action_type = action_parts[0]

    if action_type == "order_item":
        # User clicked order button
        item_id = action_parts[1] if len(action_parts) > 1 else None

        if item_id:
            # Create order for this item
            from models import MenuItem
            from models.database import get_db_context

            with get_db_context() as db:
                item = db.query(MenuItem).filter(MenuItem.id == int(item_id)).first()
                if item:
                    # Process as order message
                    async def generate():
                        async for chunk in orchestrator.process_with_a2ui(
                            session_id=action.surface_id,
                            message=f"I want to order {item.name}",
                        ):
                            yield chunk

                    return StreamingResponse(
                        generate(),
                        media_type="application/x-ndjson",
                    )

    return {"status": "ok", "action": action.action}


@router.get("/session")
async def create_session():
    """Create a new chat session"""
    session_id = str(uuid.uuid4())
    return {
        "session_id": session_id,
        "message": "Welcome to our South Indian Restaurant! How can I help you today?",
    }
