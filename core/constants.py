"""Application constants and enums."""

from enum import Enum


class Environment(str, Enum):
    """Application environment types."""

    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


class ChangeType(str, Enum):
    """Types of changes detected in books."""

    NEW = "new"
    UPDATED = "updated"
    DELETED = "deleted"
    PRICE_CHANGE = "price_change"
    AVAILABILITY_CHANGE = "availability_change"


class CrawlStatus(str, Enum):
    """Crawl session status types."""

    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"


class BookStatus(str, Enum):
    """Book status types."""

    ACTIVE = "active"
    INACTIVE = "inactive"
    ERROR = "error"


# Book rating mapping
RATING_MAP = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5,
}

# Default values
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100
DEFAULT_RATE_LIMIT = 100  # requests per hour

# Scrapy settings
DEFAULT_CONCURRENCY = 16
DEFAULT_DOWNLOAD_DELAY = 0.5
DEFAULT_TIMEOUT = 30
DEFAULT_MAX_RETRIES = 3

# Cache TTL (in seconds)
CACHE_TTL_SHORT = 60  # 1 minute
CACHE_TTL_MEDIUM = 300  # 5 minutes
CACHE_TTL_LONG = 3600  # 1 hour

# Celery task names
TASK_CRAWL_BOOKS = "scheduler.tasks.crawl_books"
TASK_DETECT_CHANGES = "scheduler.tasks.detect_changes"
TASK_SEND_NOTIFICATION = "scheduler.tasks.send_notification"
TASK_GENERATE_REPORT = "scheduler.tasks.generate_report"
