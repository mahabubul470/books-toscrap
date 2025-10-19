"""CrawlMetadata model for tracking crawl sessions."""

from datetime import datetime

from mongoengine import (
    DateTimeField,
    DictField,
    Document,
    IntField,
    ListField,
    StringField,
    URLField,
)

from core.constants import CrawlStatus


class CrawlMetadata(Document):
    """Crawl metadata document model."""

    session_id = StringField(required=True, unique=True, max_length=100)

    start_time = DateTimeField(required=True)
    end_time = DateTimeField()

    status = StringField(
        default=CrawlStatus.RUNNING.value,
        choices=[s.value for s in CrawlStatus],
    )

    # Statistics
    total_books = IntField(default=0)
    new_books = IntField(default=0)
    updated_books = IntField(default=0)
    failed_books = IntField(default=0)

    # Progress tracking
    last_page_crawled = IntField(default=0)
    last_book_url = URLField()

    # Error tracking
    errors = ListField(DictField())

    meta = {
        "collection": "crawl_metadata",
        "indexes": [
            "session_id",
            "-start_time",
        ],
    }

    def __str__(self):
        return f"CrawlMetadata(session_id={self.session_id}, status={self.status})"
