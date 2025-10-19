#!/usr/bin/env python
"""Initialize database with indexes and optionally create sample API keys."""

import secrets

from core.logging import get_logger
from database.connection import init_db
from database.indexes import create_indexes
from models.api_key import APIKey

logger = get_logger(__name__)


def create_sample_api_keys():
    """Create sample API keys for testing."""
    sample_keys = [
        {"key": "test_key_dev_123", "name": "Development Key", "rate_limit": 1000},
        {"key": "test_key_prod_456", "name": "Production Key", "rate_limit": 100},
    ]

    for key_data in sample_keys:
        existing = APIKey.objects(key=key_data["key"]).first()

        if not existing:
            api_key = APIKey(**key_data)
            api_key.save()
            logger.info("api_key_created", name=key_data["name"], key=key_data["key"])
        else:
            logger.info("api_key_exists", name=key_data["name"])


def main():
    """Main initialization function."""
    logger.info("starting_database_initialization")

    try:
        # Initialize database connection
        init_db()
        logger.info("database_connection_initialized")

        # Create indexes
        create_indexes()

        # Create sample API keys
        create_sample_api_keys()

        logger.info("database_initialization_completed")

    except Exception as e:
        logger.error("database_initialization_failed", error=str(e))
        raise


if __name__ == "__main__":
    main()
