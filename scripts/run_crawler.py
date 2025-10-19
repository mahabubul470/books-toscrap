#!/usr/bin/env python
"""Run Scrapy crawler manually."""

import subprocess
import sys

from core.logging import get_logger
from database.connection import init_db
from database.repositories import CrawlMetadataRepository
from utils.helpers import generate_session_id

logger = get_logger(__name__)


def run_crawler(session_id: str = None):
    """
    Run Scrapy crawler.

    Args:
        session_id: Optional session ID (generated if not provided)

    Returns:
        int: Exit code
    """
    if not session_id:
        session_id = generate_session_id()

    logger.info("starting_manual_crawl", session_id=session_id)

    # Initialize database
    init_db()

    # Create crawl metadata
    metadata = CrawlMetadataRepository.create(session_id)

    try:
        # Run Scrapy
        cmd = ["scrapy", "crawl", "books_spider", "-a", f"session_id={session_id}"]

        logger.info("executing_scrapy_command", command=" ".join(cmd))

        result = subprocess.run(cmd, cwd=".")

        if result.returncode == 0:
            CrawlMetadataRepository.complete(session_id, status="completed")
            logger.info("crawl_completed_successfully", session_id=session_id)
        else:
            CrawlMetadataRepository.complete(session_id, status="failed")
            logger.error("crawl_failed", session_id=session_id, code=result.returncode)

        return result.returncode

    except Exception as e:
        logger.error("crawl_error", session_id=session_id, error=str(e))
        CrawlMetadataRepository.complete(session_id, status="failed")
        return 1


def main():
    """Main function."""
    session_id = sys.argv[1] if len(sys.argv) > 1 else None

    exit_code = run_crawler(session_id)

    sys.exit(exit_code)


if __name__ == "__main__":
    main()
