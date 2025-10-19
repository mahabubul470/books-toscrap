"""Database connection management."""

from typing import Optional
from urllib.parse import quote_plus

from mongoengine import connect, disconnect
from motor.motor_asyncio import AsyncIOMotorClient

from core.config import settings
from core.logging import get_logger

logger = get_logger(__name__)


class DatabaseManager:
    """Manage MongoDB connections for both sync (MongoEngine) and async (Motor)."""

    _sync_connection = None
    _async_client: Optional[AsyncIOMotorClient] = None

    @classmethod
    def connect_sync(cls):
        """Connect to MongoDB using MongoEngine (for Scrapy and Celery)."""
        if cls._sync_connection is None:
            try:
                cls._sync_connection = connect(
                    db=settings.mongodb_database,
                    host=settings.mongodb_uri,
                    username=settings.mongo_root_user,
                    password=settings.mongo_root_password,
                    authentication_source="admin",
                )
                logger.info(
                    "mongodb_connected",
                    database=settings.mongodb_database,
                    mode="sync",
                )
            except Exception as e:
                logger.error("mongodb_connection_failed", error=str(e), mode="sync")
                raise

        return cls._sync_connection

    @classmethod
    def disconnect_sync(cls):
        """Disconnect MongoEngine connection."""
        if cls._sync_connection is not None:
            disconnect()
            cls._sync_connection = None
            logger.info("mongodb_disconnected", mode="sync")

    @classmethod
    def get_async_client(cls) -> AsyncIOMotorClient:
        """Get async MongoDB client (for FastAPI)."""
        if cls._async_client is None:
            # URL-encode credentials to handle special characters
            encoded_user = quote_plus(settings.mongo_root_user)
            encoded_password = quote_plus(settings.mongo_root_password)
            
            # Remove any existing credentials from URI and add encoded ones
            base_uri = settings.mongodb_uri.replace("mongodb://", "").split("@")[-1]
            connection_string = f"mongodb://{encoded_user}:{encoded_password}@{base_uri}?authSource=admin"

            cls._async_client = AsyncIOMotorClient(connection_string)
            logger.info(
                "mongodb_connected",
                database=settings.mongodb_database,
                mode="async",
            )

        return cls._async_client

    @classmethod
    def get_async_database(cls):
        """Get async database instance."""
        client = cls.get_async_client()
        return client[settings.mongodb_database]

    @classmethod
    async def close_async_client(cls):
        """Close async MongoDB client."""
        if cls._async_client is not None:
            cls._async_client.close()
            cls._async_client = None
            logger.info("mongodb_disconnected", mode="async")


# Convenience functions
def init_db():
    """Initialize database connection."""
    return DatabaseManager.connect_sync()


def close_db():
    """Close database connection."""
    DatabaseManager.disconnect_sync()


async def get_database():
    """Get async database instance (FastAPI dependency)."""
    return DatabaseManager.get_async_database()
