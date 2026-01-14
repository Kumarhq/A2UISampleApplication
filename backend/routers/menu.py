"""
Menu Router
Handles menu item retrieval and A2UI rendering
"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import Optional

from models import get_db, MenuItem
from a2ui import A2UIRenderer

router = APIRouter(prefix="/api/menu", tags=["menu"])


@router.get("/")
async def get_menu(
    category: Optional[str] = None,
    db: Session = Depends(get_db),
):
    """Get all menu items, optionally filtered by category"""
    query = db.query(MenuItem).filter(MenuItem.is_available == True)

    if category:
        query = query.filter(MenuItem.category == category)

    items = query.all()
    return {"items": [item.to_dict() for item in items]}


@router.get("/stream")
async def get_menu_stream(
    category: Optional[str] = None,
    db: Session = Depends(get_db),
):
    """
    Stream menu as A2UI components.

    Returns JSONL stream that renders menu cards.
    """
    query = db.query(MenuItem).filter(MenuItem.is_available == True)

    if category:
        query = query.filter(MenuItem.category == category)

    items = query.all()
    renderer = A2UIRenderer()

    async def generate():
        async for chunk in renderer.render_menu_list(
            surface_id="menu_surface",
            items=[item.to_dict() for item in items],
        ):
            yield chunk

    return StreamingResponse(
        generate(),
        media_type="application/x-ndjson",
        headers={"Cache-Control": "no-cache"},
    )


@router.get("/{item_id}")
async def get_menu_item(
    item_id: int,
    db: Session = Depends(get_db),
):
    """Get a specific menu item"""
    item = db.query(MenuItem).filter(MenuItem.id == item_id).first()

    if not item:
        raise HTTPException(status_code=404, detail="Menu item not found")

    return item.to_dict()


@router.get("/{item_id}/stream")
async def get_menu_item_stream(
    item_id: int,
    db: Session = Depends(get_db),
):
    """Stream a single menu item as A2UI component"""
    item = db.query(MenuItem).filter(MenuItem.id == item_id).first()

    if not item:
        raise HTTPException(status_code=404, detail="Menu item not found")

    renderer = A2UIRenderer()

    async def generate():
        async for chunk in renderer.render_menu_item(
            surface_id=f"menu_item_{item_id}",
            item_id=str(item_id),
            name=item.name,
            description=item.description,
            price=item.price,
            image_url=item.image_url or "/api/images/placeholder.png",
            category=item.category,
        ):
            yield chunk

    return StreamingResponse(
        generate(),
        media_type="application/x-ndjson",
    )


@router.get("/categories/list")
async def get_categories(db: Session = Depends(get_db)):
    """Get all available menu categories"""
    categories = db.query(MenuItem.category).distinct().all()
    return {"categories": [c[0] for c in categories]}
