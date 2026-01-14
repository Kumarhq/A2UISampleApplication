"""
South Indian Restaurant - A2UI Application
Main FastAPI application with A2UI protocol support
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import os

from config import settings
from models import init_db, Base, engine
from models.database import SessionLocal
from models.menu import MenuItem, DEFAULT_MENU_ITEMS
from routers import chat_router, menu_router, orders_router
from agents import ImageAgent
from llm import LLMFactory


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan - initialize database and seed data"""
    # Initialize database
    init_db()

    # Seed menu items if empty
    db = SessionLocal()
    try:
        if db.query(MenuItem).count() == 0:
            print("Seeding menu items...")

            # Get image URLs
            config = {
                "provider": "kimi",
                "api_key": settings.kimi_api_key or "demo",
            }

            # Create a simple LLM for image agent (if available)
            try:
                llm = LLMFactory.create(
                    provider=config["provider"],
                    api_key=config["api_key"],
                )
                image_agent = ImageAgent(llm)
            except Exception:
                image_agent = None

            for item_data in DEFAULT_MENU_ITEMS:
                # Get image URL
                if image_agent:
                    image_url = image_agent.get_image_url(item_data["name"])
                else:
                    image_url = f"https://placehold.co/400x300/e65100/ffffff?text={item_data['name'].replace(' ', '+')}"

                item = MenuItem(
                    name=item_data["name"],
                    description=item_data["description"],
                    price=item_data["price"],
                    category=item_data["category"],
                    image_url=image_url,
                    is_vegetarian=item_data.get("is_vegetarian", True),
                    spice_level=item_data.get("spice_level", 2),
                    prep_time_minutes=item_data.get("prep_time_minutes", 15),
                )
                db.add(item)

            db.commit()
            print(f"Seeded {len(DEFAULT_MENU_ITEMS)} menu items")

    finally:
        db.close()

    yield

    # Cleanup (if needed)
    print("Application shutdown")


# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    description="South Indian Restaurant with A2UI Protocol and Kimi K2 LLM",
    version="1.0.0",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create static directory if not exists
os.makedirs("static/images", exist_ok=True)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Include routers
app.include_router(chat_router)
app.include_router(menu_router)
app.include_router(orders_router)


@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "name": settings.app_name,
        "version": "1.0.0",
        "description": "South Indian Restaurant API with A2UI Protocol",
        "a2ui_version": "0.8",
        "endpoints": {
            "chat": "/api/chat/stream?message=<your_message>",
            "menu": "/api/menu/stream",
            "orders": "/api/orders",
        },
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "llm_provider": settings.llm_provider,
        "database": "connected",
    }


@app.get("/api/a2ui/catalog")
async def get_a2ui_catalog():
    """
    Get A2UI component catalog supported by this application.

    Returns the list of component types the client can render.
    """
    return {
        "catalog_id": "south-indian-restaurant",
        "version": "1.0.0",
        "components": [
            {
                "type": "Text",
                "description": "Text display component",
                "properties": ["text", "style", "color"],
            },
            {
                "type": "Button",
                "description": "Interactive button",
                "properties": ["label", "action", "variant", "disabled"],
            },
            {
                "type": "Image",
                "description": "Image display",
                "properties": ["src", "alt", "width", "height"],
            },
            {
                "type": "Card",
                "description": "Container card",
                "properties": ["children", "title", "padding"],
            },
            {
                "type": "List",
                "description": "List container",
                "properties": ["children", "items_path", "template_id"],
            },
            {
                "type": "Column",
                "description": "Vertical layout",
                "properties": ["children", "gap", "align"],
            },
            {
                "type": "Row",
                "description": "Horizontal layout",
                "properties": ["children", "gap", "align", "justify"],
            },
            {
                "type": "Progress",
                "description": "Progress indicator",
                "properties": ["value", "label", "status"],
            },
            {
                "type": "Badge",
                "description": "Status badge",
                "properties": ["text", "variant"],
            },
            {
                "type": "Input",
                "description": "Text input",
                "properties": ["placeholder", "value", "action"],
            },
        ],
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
