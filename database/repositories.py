"""Data repository layer for database operations."""

from datetime import datetime
from typing import Any, Dict, List, Optional

from mongoengine import Q

from core.constants import ChangeType
from core.logging import get_logger
from models.book import Book
from models.change_log import ChangeLog
from models.crawl_metadata import CrawlMetadata

logger = get_logger(__name__)


class BookRepository:
    """Repository for Book model operations."""

    @staticmethod
    def find_by_id(book_id: str) -> Optional[Book]:
        """Find book by ID."""
        return Book.objects(book_id=book_id).first()

    @staticmethod
    def find_all(
        skip: int = 0,
        limit: int = 20,
        category: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        rating: Optional[int] = None,
        sort_by: str = "-created_at",
    ) -> List[Book]:
        """Find books with filters and pagination."""
        query = Q()

        if category:
            query &= Q(category=category)
        if min_price is not None:
            query &= Q(price_incl_tax__gte=min_price)
        if max_price is not None:
            query &= Q(price_incl_tax__lte=max_price)
        if rating is not None:
            query &= Q(rating=rating)

        return Book.objects(query).order_by(sort_by).skip(skip).limit(limit)

    @staticmethod
    def count(
        category: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        rating: Optional[int] = None,
    ) -> int:
        """Count books with filters."""
        query = Q()

        if category:
            query &= Q(category=category)
        if min_price is not None:
            query &= Q(price_incl_tax__gte=min_price)
        if max_price is not None:
            query &= Q(price_incl_tax__lte=max_price)
        if rating is not None:
            query &= Q(rating=rating)

        return Book.objects(query).count()

    @staticmethod
    def upsert(book_data: Dict[str, Any]) -> Book:
        """Create or update book."""
        book_id = book_data.get("book_id")

        book = Book.objects(book_id=book_id).first()

        if book:
            # Update existing book
            for key, value in book_data.items():
                setattr(book, key, value)
            book.save()
            logger.info("book_updated", book_id=book_id)
        else:
            # Create new book
            book = Book(**book_data)
            book.save()
            logger.info("book_created", book_id=book_id)

        return book

    @staticmethod
    def get_all_categories() -> List[str]:
        """Get all unique categories."""
        return Book.objects().distinct("category")


class ChangeLogRepository:
    """Repository for ChangeLog model operations."""

    @staticmethod
    def create(
        book_id: str,
        change_type: ChangeType,
        book_name: Optional[str] = None,
        field_changed: Optional[str] = None,
        old_value: Optional[str] = None,
        new_value: Optional[str] = None,
        session_id: Optional[str] = None,
    ) -> ChangeLog:
        """Create new change log entry."""
        change_log = ChangeLog(
            book_id=book_id,
            book_name=book_name,
            change_type=change_type.value,
            field_changed=field_changed,
            old_value=str(old_value) if old_value is not None else None,
            new_value=str(new_value) if new_value is not None else None,
            crawl_session_id=session_id,
        )
        change_log.save()

        logger.info(
            "change_logged",
            book_id=book_id,
            change_type=change_type.value,
            field=field_changed,
        )

        return change_log

    @staticmethod
    def find_recent(
        limit: int = 100,
        book_id: Optional[str] = None,
        change_type: Optional[str] = None,
        since: Optional[datetime] = None,
    ) -> List[ChangeLog]:
        """Find recent change logs."""
        query = Q()

        if book_id:
            query &= Q(book_id=book_id)
        if change_type:
            query &= Q(change_type=change_type)
        if since:
            query &= Q(timestamp__gte=since)

        return ChangeLog.objects(query).order_by("-timestamp").limit(limit)


class CrawlMetadataRepository:
    """Repository for CrawlMetadata model operations."""

    @staticmethod
    def create(session_id: str) -> CrawlMetadata:
        """Create new crawl metadata."""
        metadata = CrawlMetadata(
            session_id=session_id,
            start_time=datetime.utcnow(),
        )
        metadata.save()

        logger.info("crawl_session_created", session_id=session_id)
        return metadata

    @staticmethod
    def update_stats(
        session_id: str,
        total_books: Optional[int] = None,
        new_books: Optional[int] = None,
        updated_books: Optional[int] = None,
        failed_books: Optional[int] = None,
    ) -> Optional[CrawlMetadata]:
        """Update crawl statistics."""
        metadata = CrawlMetadata.objects(session_id=session_id).first()

        if metadata:
            if total_books is not None:
                metadata.total_books = total_books
            if new_books is not None:
                metadata.new_books = new_books
            if updated_books is not None:
                metadata.updated_books = updated_books
            if failed_books is not None:
                metadata.failed_books = failed_books

            metadata.save()

        return metadata

    @staticmethod
    def complete(session_id: str, status: str = "completed") -> Optional[CrawlMetadata]:
        """Mark crawl as completed."""
        metadata = CrawlMetadata.objects(session_id=session_id).first()

        if metadata:
            metadata.status = status
            metadata.end_time = datetime.utcnow()
            metadata.save()

            logger.info("crawl_session_completed", session_id=session_id, status=status)

        return metadata

    @staticmethod
    def get_latest() -> Optional[CrawlMetadata]:
        """Get latest crawl metadata."""
        return CrawlMetadata.objects().order_by("-start_time").first()
