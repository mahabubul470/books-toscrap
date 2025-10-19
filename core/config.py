"""Application configuration using Pydantic Settings."""

from typing import List, Optional

from pydantic import Field, MongoDsn, RedisDsn, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from core.constants import Environment


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    environment: Environment = Field(default=Environment.DEVELOPMENT)
    debug: bool = Field(default=False)
    app_name: str = Field(default="Books to Scrape Crawler")
    app_version: str = Field(default="0.1.0")

    # MongoDB
    mongodb_uri: str = Field(default="mongodb://localhost:27017")
    mongodb_database: str = Field(default="books_toscrape")
    mongo_root_user: str = Field(default="admin")
    mongo_root_password: str = Field(default="admin123")

    # Redis
    redis_url: str = Field(default="redis://localhost:6379/0")

    # Celery
    celery_broker_url: str = Field(default="redis://localhost:6379/1")
    celery_result_backend: str = Field(default="redis://localhost:6379/2")
    celery_task_serializer: str = Field(default="json")
    celery_result_serializer: str = Field(default="json")
    celery_accept_content: str = Field(default="json")  # Celery expects comma-separated
    celery_timezone: str = Field(default="UTC")
    celery_enable_utc: bool = Field(default=True)

    # API
    api_host: str = Field(default="0.0.0.0")
    api_port: int = Field(default=8000)
    api_keys: List[str] = Field(default=["test_key_1", "test_key_2", "test_key_3"])
    rate_limit: int = Field(default=100)
    cors_origins: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:8080"]
    )

    # Crawler (Scrapy)
    base_url: str = Field(default="https://books.toscrape.com")
    crawler_concurrency: int = Field(default=16)
    crawler_download_delay: float = Field(default=0.5)
    crawler_timeout: int = Field(default=30)
    crawler_max_retries: int = Field(default=3)
    crawler_user_agent: str = Field(
        default="Mozilla/5.0 (compatible; BooksBot/1.0)"
    )
    robotstxt_obey: bool = Field(default=True)

    # Scheduler
    schedule_hour: int = Field(default=2)
    schedule_minute: int = Field(default=0)
    timezone: str = Field(default="UTC")
    enable_scheduler: bool = Field(default=True)

    # Notifications
    enable_email_alerts: bool = Field(default=False)
    smtp_host: str = Field(default="smtp.gmail.com")
    smtp_port: int = Field(default=587)
    smtp_use_tls: bool = Field(default=True)
    smtp_user: Optional[str] = Field(default=None)
    smtp_password: Optional[str] = Field(default=None)
    alert_email: Optional[str] = Field(default=None)

    # Logging
    log_level: str = Field(default="INFO")
    log_format: str = Field(default="json")
    scrapy_log_level: str = Field(default="INFO")

    @field_validator("api_keys", mode="before")
    @classmethod
    def parse_api_keys(cls, v):
        """Parse API keys from comma-separated string or list."""
        if isinstance(v, str):
            return [key.strip() for key in v.split(",") if key.strip()]
        return v

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, v):
        """Parse CORS origins from comma-separated string or list."""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v

    @property
    def mongodb_connection_string(self) -> str:
        """Get MongoDB connection string with authentication."""
        return self.mongodb_uri.replace(
            "mongodb://", f"mongodb://{self.mongo_root_user}:{self.mongo_root_password}@"
        )

    @property
    def is_development(self) -> bool:
        """Check if running in development mode."""
        return self.environment == Environment.DEVELOPMENT

    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return self.environment == Environment.PRODUCTION


# Global settings instance
settings = Settings()
