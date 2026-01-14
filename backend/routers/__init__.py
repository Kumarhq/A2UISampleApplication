from .chat import router as chat_router
from .menu import router as menu_router
from .orders import router as orders_router

__all__ = ["chat_router", "menu_router", "orders_router"]
