"""
Order Model
Tracks customer orders and their status through the workflow
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Enum, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
import uuid
from .database import Base


class OrderStatus(str, enum.Enum):
    """Order status enum tracking the order lifecycle"""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PREPARING = "preparing"
    READY = "ready"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class Order(Base):
    """Customer order"""
    __tablename__ = "orders"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    customer_name = Column(String(100), nullable=True)
    customer_message = Column(Text, nullable=True)  # Original customer request

    menu_item_id = Column(Integer, ForeignKey("menu_items.id"), nullable=False)
    quantity = Column(Integer, default=1)
    total_price = Column(Float, nullable=False)

    status = Column(Enum(OrderStatus), default=OrderStatus.PENDING)
    progress = Column(Integer, default=0)  # 0-100

    created_at = Column(DateTime, default=datetime.utcnow)
    confirmed_at = Column(DateTime, nullable=True)
    preparing_at = Column(DateTime, nullable=True)
    ready_at = Column(DateTime, nullable=True)
    delivered_at = Column(DateTime, nullable=True)

    estimated_ready_time = Column(DateTime, nullable=True)
    notes = Column(Text, nullable=True)

    # Relationship
    menu_item = relationship("MenuItem")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "customer_name": self.customer_name,
            "customer_message": self.customer_message,
            "menu_item_id": self.menu_item_id,
            "menu_item": self.menu_item.to_dict() if self.menu_item else None,
            "quantity": self.quantity,
            "total_price": self.total_price,
            "status": self.status.value,
            "progress": self.progress,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "confirmed_at": self.confirmed_at.isoformat() if self.confirmed_at else None,
            "preparing_at": self.preparing_at.isoformat() if self.preparing_at else None,
            "ready_at": self.ready_at.isoformat() if self.ready_at else None,
            "delivered_at": self.delivered_at.isoformat() if self.delivered_at else None,
            "estimated_ready_time": self.estimated_ready_time.isoformat() if self.estimated_ready_time else None,
            "notes": self.notes,
        }

    def get_status_steps(self) -> list[dict]:
        """Get order status as step list for progress UI"""
        steps = [
            {
                "name": "Order Placed",
                "completed": True,
                "current": self.status == OrderStatus.PENDING,
                "time": self.created_at.strftime("%H:%M") if self.created_at else "",
            },
            {
                "name": "Confirmed",
                "completed": self.status.value in ["confirmed", "preparing", "ready", "out_for_delivery", "delivered"],
                "current": self.status == OrderStatus.CONFIRMED,
                "time": self.confirmed_at.strftime("%H:%M") if self.confirmed_at else "",
            },
            {
                "name": "Preparing",
                "completed": self.status.value in ["preparing", "ready", "out_for_delivery", "delivered"],
                "current": self.status == OrderStatus.PREPARING,
                "time": self.preparing_at.strftime("%H:%M") if self.preparing_at else "",
            },
            {
                "name": "Ready",
                "completed": self.status.value in ["ready", "out_for_delivery", "delivered"],
                "current": self.status == OrderStatus.READY,
                "time": self.ready_at.strftime("%H:%M") if self.ready_at else "",
            },
            {
                "name": "Delivered",
                "completed": self.status == OrderStatus.DELIVERED,
                "current": self.status == OrderStatus.DELIVERED,
                "time": self.delivered_at.strftime("%H:%M") if self.delivered_at else "",
            },
        ]
        return steps
