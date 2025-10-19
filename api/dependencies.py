"""FastAPI dependencies."""

from typing import AsyncGenerator

from motor.motor_asyncio import AsyncIOMotorDatabase

from database.connection import DatabaseManager


async def get_db() -> AsyncGenerator[AsyncIOMotorDatabase, None]:
    """
    Get async database dependency.

    Yields:
        AsyncIOMotorDatabase instance
    """
    db = DatabaseManager.get_async_database()
    try:
        yield db
    finally:
        pass  # Connection pooling handles cleanup
