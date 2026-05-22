"""Configuration management using Pydantic Settings."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Server
    port: int = 3001
    environment: str = "development"
    api_secret_key: str = "change-me-in-production-use-strong-random-key"

    # Database
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/light_health_content"

    # Anthropic API
    anthropic_api_key: str = ""
    claude_model: str = "claude-haiku-4-5-20251001"

    # Shopify
    shopify_store_domain: str = ""
    shopify_access_token: str = ""
    shopify_default_blog_id: str = ""
    shopify_api_version: str = "2024-01"

    # Pipeline Settings
    pipeline_enabled: bool = True
    quality_gate_threshold: int = 80
    slack_webhook_url: str = ""

    # Frontend
    frontend_url: str = "http://localhost:3000"

    class Config:
        env_file = ".env"
        case_sensitive = False


# Create global settings instance
settings = Settings()


def get_settings() -> Settings:
    """Return the global settings instance.

    Provided for modules (Alembic env, seed scripts) that expect a
    callable accessor rather than importing the ``settings`` object.
    """
    return settings
