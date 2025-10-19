"""Database index creation script."""

from core.logging import get_logger
from database.connection import init_db
from models.api_key import APIKey
from models.book import Book
from models.change_log import ChangeLog
from models.crawl_metadata import CrawlMetadata

logger = get_logger(__name__)


def create_indexes():
    """Create all database indexes."""
    logger.info("creating_indexes")

    try:
        # Initialize database connection
        init_db()

        # Ensure indexes for all models
        Book.ensure_indexes()
        logger.info("indexes_created", collection="books")

        ChangeLog.ensure_indexes()
        logger.info("indexes_created", collection="change_logs")

        CrawlMetadata.ensure_indexes()
        logger.info("indexes_created", collection="crawl_metadata")

        APIKey.ensure_indexes()
        logger.info("indexes_created", collection="api_keys")

        logger.info("all_indexes_created")

    except Exception as e:
        logger.error("index_creation_failed", error=str(e))
        raise


if __name__ == "__main__":
    create_indexes()
