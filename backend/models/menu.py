"""
Menu Item Model
South Indian Restaurant dishes
"""
from sqlalchemy import Column, Integer, String, Float, Boolean, Text
from .database import Base


class MenuItem(Base):
    """Menu item for the South Indian restaurant"""
    __tablename__ = "menu_items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=False)
    price = Column(Float, nullable=False)
    category = Column(String(50), nullable=False)  # "dosa", "idli", "rice", "curry", "beverage"
    image_url = Column(String(500), nullable=True)
    is_vegetarian = Column(Boolean, default=True)
    is_available = Column(Boolean, default=True)
    spice_level = Column(Integer, default=2)  # 1-5 scale
    prep_time_minutes = Column(Integer, default=15)

    def to_dict(self) -> dict:
        return {
            "id": str(self.id),
            "name": self.name,
            "description": self.description,
            "price": self.price,
            "category": self.category,
            "image_url": self.image_url or "/api/images/placeholder.png",
            "is_vegetarian": self.is_vegetarian,
            "is_available": self.is_available,
            "spice_level": self.spice_level,
            "prep_time_minutes": self.prep_time_minutes,
        }


# Default menu items for South Indian Restaurant
DEFAULT_MENU_ITEMS = [
    {
        "name": "Masala Dosa",
        "description": "Crispy golden crepe made from fermented rice and lentil batter, filled with spiced potato masala. Served with sambar and coconut chutney.",
        "price": 120.00,
        "category": "dosa",
        "is_vegetarian": True,
        "spice_level": 3,
        "prep_time_minutes": 12,
    },
    {
        "name": "Plain Dosa",
        "description": "Classic thin and crispy rice crepe, perfectly golden. Served with sambar and variety of chutneys.",
        "price": 80.00,
        "category": "dosa",
        "is_vegetarian": True,
        "spice_level": 1,
        "prep_time_minutes": 10,
    },
    {
        "name": "Ghee Roast Dosa",
        "description": "Extra crispy dosa roasted with generous amount of pure ghee. A rich indulgent treat.",
        "price": 140.00,
        "category": "dosa",
        "is_vegetarian": True,
        "spice_level": 2,
        "prep_time_minutes": 12,
    },
    {
        "name": "Idli Sambar",
        "description": "Soft steamed rice cakes served with aromatic sambar and fresh coconut chutney. Classic South Indian breakfast.",
        "price": 60.00,
        "category": "idli",
        "is_vegetarian": True,
        "spice_level": 2,
        "prep_time_minutes": 8,
    },
    {
        "name": "Medu Vada",
        "description": "Crispy fried lentil donuts with a soft interior. Served with sambar and coconut chutney.",
        "price": 70.00,
        "category": "snacks",
        "is_vegetarian": True,
        "spice_level": 2,
        "prep_time_minutes": 10,
    },
    {
        "name": "Uttapam",
        "description": "Thick savory pancake topped with onions, tomatoes, and green chilies. Served with sambar and chutney.",
        "price": 100.00,
        "category": "dosa",
        "is_vegetarian": True,
        "spice_level": 2,
        "prep_time_minutes": 12,
    },
    {
        "name": "Curd Rice",
        "description": "Comfort food - rice mixed with fresh yogurt, tempered with mustard seeds, curry leaves, and green chilies.",
        "price": 80.00,
        "category": "rice",
        "is_vegetarian": True,
        "spice_level": 1,
        "prep_time_minutes": 5,
    },
    {
        "name": "Sambar Rice",
        "description": "Flavorful rice mixed with hot sambar, topped with ghee and papad.",
        "price": 90.00,
        "category": "rice",
        "is_vegetarian": True,
        "spice_level": 3,
        "prep_time_minutes": 8,
    },
    {
        "name": "Rasam",
        "description": "Traditional South Indian soup with tamarind, tomatoes, and aromatic spices. Perfect digestive.",
        "price": 50.00,
        "category": "soup",
        "is_vegetarian": True,
        "spice_level": 3,
        "prep_time_minutes": 5,
    },
    {
        "name": "Filter Coffee",
        "description": "Authentic South Indian filter coffee - strong decoction mixed with hot milk, served in traditional tumbler.",
        "price": 40.00,
        "category": "beverage",
        "is_vegetarian": True,
        "spice_level": 0,
        "prep_time_minutes": 3,
    },
    {
        "name": "Mango Lassi",
        "description": "Refreshing yogurt-based drink blended with sweet Alphonso mangoes.",
        "price": 70.00,
        "category": "beverage",
        "is_vegetarian": True,
        "spice_level": 0,
        "prep_time_minutes": 3,
    },
    {
        "name": "Pongal",
        "description": "Creamy rice and lentil dish cooked with black pepper, cumin, and ghee. Traditional comfort food.",
        "price": 90.00,
        "category": "rice",
        "is_vegetarian": True,
        "spice_level": 2,
        "prep_time_minutes": 10,
    },
]
