"""
Application Configuration
Loads settings from environment variables
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment"""

    # Application
    app_name: str = "South Indian Restaurant - A2UI"
    debug: bool = False

    # Database
    database_url: str = "sqlite:///./restaurant.db"

    # LLM Configuration
    llm_provider: str = "kimi"  # "kimi", "openai", "anthropic"

    # Kimi K2 Settings
    kimi_api_key: Optional[str] = None
    kimi_api_base: str = "https://api.moonshot.cn/v1"
    kimi_model: str = "moonshot-v1-128k"

    # OpenAI Settings (fallback)
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-4-turbo-preview"

    # CORS
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:5173"]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()


def get_llm_config() -> dict:
    """Get LLM configuration based on provider"""
    provider = settings.llm_provider.lower()

    if provider == "kimi":
        return {
            "provider": "kimi",
            "api_key": settings.kimi_api_key,
            "base_url": settings.kimi_api_base,
            "model": settings.kimi_model,
        }
    elif provider == "openai":
        return {
            "provider": "openai",
            "api_key": settings.openai_api_key,
            "base_url": None,
            "model": settings.openai_model,
        }
    elif provider == "mock":
        return {
            "provider": "mock",
            "api_key": "mock",
            "base_url": None,
            "model": "mock-llm-v1",
        }
    else:
        raise ValueError(f"Unsupported LLM provider: {provider}")
