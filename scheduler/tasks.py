"""Celery tasks for crawler scheduling."""

import subprocess
from datetime import datetime

from celery import Task

from core.logging import get_logger
from database.connection import init_db
from database.repositories import CrawlMetadataRepository
from scheduler.celery_app import app
from utils.helpers import generate_session_id

logger = get_logger(__name__)


class DatabaseTask(Task):
    """Base task that ensures database connection."""

    _db_initialized = False

    def __call__(self, *args, **kwargs):
        """Initialize database before running task."""
        if not self._db_initialized:
            init_db()
            self._db_initialized = True
        return super().__call__(*args, **kwargs)


@app.task(base=DatabaseTask, bind=True, name="scheduler.tasks.crawl_books_task")
def crawl_books_task(self):
    """
    Celery task to run the Scrapy crawler.

    Returns:
        dict: Crawl statistics
    """
    session_id = generate_session_id()

    logger.info("crawl_task_started", session_id=session_id, task_id=self.request.id)

    # Create crawl metadata
    metadata = CrawlMetadataRepository.create(session_id)

    try:
        # Run Scrapy crawler
        logger.info("starting_scrapy_crawler", session_id=session_id)

        # Use subprocess to run Scrapy
        result = subprocess.run(
            [
                "scrapy",
                "crawl",
                "books_spider",
                "-a",
                f"session_id={session_id}",
            ],
            capture_output=True,
            text=True,
            cwd="/app",  # Adjust based on your setup
            timeout=3600,  # 1 hour timeout
        )

        if result.returncode == 0:
            logger.info(
                "scrapy_crawler_completed",
                session_id=session_id,
                stdout=result.stdout[-500:] if result.stdout else None,
            )

            # Mark as completed
            CrawlMetadataRepository.complete(session_id, status="completed")

            return {
                "session_id": session_id,
                "status": "completed",
                "message": "Crawl completed successfully",
            }
        else:
            logger.error(
                "scrapy_crawler_failed",
                session_id=session_id,
                return_code=result.returncode,
                stderr=result.stderr[-500:] if result.stderr else None,
            )

            # Mark as failed
            CrawlMetadataRepository.complete(session_id, status="failed")

            return {
                "session_id": session_id,
                "status": "failed",
                "message": "Crawl failed",
                "error": result.stderr[-500:] if result.stderr else None,
            }

    except subprocess.TimeoutExpired:
        logger.error("scrapy_crawler_timeout", session_id=session_id)
        CrawlMetadataRepository.complete(session_id, status="failed")

        return {
            "session_id": session_id,
            "status": "failed",
            "message": "Crawl timed out",
        }

    except Exception as e:
        logger.error("crawl_task_error", session_id=session_id, error=str(e))
        CrawlMetadataRepository.complete(session_id, status="failed")

        return {
            "session_id": session_id,
            "status": "failed",
            "message": str(e),
        }


@app.task(base=DatabaseTask, name="scheduler.tasks.get_crawl_stats")
def get_crawl_stats_task():
    """
    Get statistics from last crawl.

    Returns:
        dict: Crawl statistics
    """
    logger.info("getting_crawl_stats")

    metadata = CrawlMetadataRepository.get_latest()

    if not metadata:
        return {"message": "No crawl data found"}

    return {
        "session_id": metadata.session_id,
        "status": metadata.status,
        "start_time": metadata.start_time.isoformat() if metadata.start_time else None,
        "end_time": metadata.end_time.isoformat() if metadata.end_time else None,
        "total_books": metadata.total_books,
        "new_books": metadata.new_books,
        "updated_books": metadata.updated_books,
        "failed_books": metadata.failed_books,
    }


@app.task(name="scheduler.tasks.test_task")
def test_task():
    """
    Simple test task.

    Returns:
        dict: Test message
    """
    logger.info("test_task_executed")

    return {
        "message": "Test task executed successfully",
        "timestamp": datetime.utcnow().isoformat(),
    }
