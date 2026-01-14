"""
Image Agent
Generates and manages dish images

Responsibilities:
- Generate placeholder images for dishes
- Manage image URLs
- Could be extended to use AI image generation
"""
import os
import hashlib
from pathlib import Path
from .base import BaseAgent, AgentContext, AgentResponse
from llm import BaseLLM


class ImageAgent(BaseAgent):
    """
    Agent responsible for dish image management.
    Currently uses placeholder images with option to extend for AI generation.
    """

    # Pre-defined image URLs for demo (using placeholder service)
    DISH_IMAGES = {
        "masala dosa": "https://images.unsplash.com/photo-1630383249896-424e482df921?w=400&h=300&fit=crop",
        "plain dosa": "https://images.unsplash.com/photo-1630383249896-424e482df921?w=400&h=300&fit=crop",
        "ghee roast dosa": "https://images.unsplash.com/photo-1630383249896-424e482df921?w=400&h=300&fit=crop",
        "idli sambar": "https://images.unsplash.com/photo-1589301760014-d929f3979dbc?w=400&h=300&fit=crop",
        "medu vada": "https://images.unsplash.com/photo-1606491956689-2ea866880c84?w=400&h=300&fit=crop",
        "uttapam": "https://images.unsplash.com/photo-1630383249896-424e482df921?w=400&h=300&fit=crop",
        "curd rice": "https://images.unsplash.com/photo-1596797038530-2c107229654b?w=400&h=300&fit=crop",
        "sambar rice": "https://images.unsplash.com/photo-1596797038530-2c107229654b?w=400&h=300&fit=crop",
        "rasam": "https://images.unsplash.com/photo-1547592180-85f173990554?w=400&h=300&fit=crop",
        "filter coffee": "https://images.unsplash.com/photo-1461023058943-07fcbe16d735?w=400&h=300&fit=crop",
        "mango lassi": "https://images.unsplash.com/photo-1527661591475-527312dd65f5?w=400&h=300&fit=crop",
        "pongal": "https://images.unsplash.com/photo-1596797038530-2c107229654b?w=400&h=300&fit=crop",
    }

    DEFAULT_IMAGE = "https://images.unsplash.com/photo-1567337710282-00832b415979?w=400&h=300&fit=crop"

    def __init__(self, llm: BaseLLM):
        super().__init__(llm, "ImageAgent")
        self.image_dir = Path("static/images")
        self.image_dir.mkdir(parents=True, exist_ok=True)

    def _build_system_prompt(self) -> str:
        """Prompt for image description generation"""
        return """You are an image description generator for South Indian food.
Generate a brief, appetizing description for the dish image.

RESPOND ONLY WITH JSON:
{
    "description": "brief appetizing description",
    "colors": ["dominant", "colors"]
}

Keep under 20 words. Focus on visual appeal."""

    async def process(self, context: AgentContext) -> AgentResponse:
        """Get image for a dish"""
        dish_name = context.additional_data.get("dish_name", "") if context.additional_data else ""

        image_url = self.get_image_url(dish_name)

        # Get description from LLM
        llm_response = await self._call_llm(
            user_message=f"Describe image for: {dish_name}",
            max_tokens=50,
        )

        return AgentResponse(
            agent_name=self.name,
            message=f"Image ready for {dish_name}",
            data={
                "dish_name": dish_name,
                "image_url": image_url,
                "description": llm_response,
            },
        )

    def get_image_url(self, dish_name: str) -> str:
        """Get image URL for a dish"""
        dish_key = dish_name.lower().strip()

        # Check exact match
        if dish_key in self.DISH_IMAGES:
            return self.DISH_IMAGES[dish_key]

        # Check partial match
        for key, url in self.DISH_IMAGES.items():
            if key in dish_key or dish_key in key:
                return url

        return self.DEFAULT_IMAGE

    def generate_placeholder_url(self, dish_name: str, width: int = 400, height: int = 300) -> str:
        """Generate a placeholder image URL with dish name"""
        # Create a deterministic color based on dish name
        hash_val = hashlib.md5(dish_name.encode()).hexdigest()[:6]

        # Use placeholder service
        text = dish_name.replace(" ", "+")
        return f"https://placehold.co/{width}x{height}/{hash_val}/ffffff?text={text}"
