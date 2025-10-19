"""Scrapy pipelines for data processing."""

from decimal import Decimal

from itemadapter import ItemAdapter

from core.constants import ChangeType
from core.logging import get_logger
from database.connection import init_db
from database.repositories import BookRepository, ChangeLogRepository
from models.book import Book
from utils.hashing import generate_book_hash

logger = get_logger(__name__)


class ValidationPipeline:
    """Validate scraped items."""

    def process_item(self, item, spider):
        """
        Validate item fields.

        Args:
            item: Scraped item
            spider: Spider instance

        Returns:
            Validated item

        Raises:
            DropItem: If validation fails
        """
        adapter = ItemAdapter(item)

        # Required fields
        required_fields = [
            "book_id",
            "name",
            "category",
            "price_incl_tax",
            "price_excl_tax",
            "rating",
            "image_url",
            "source_url",
        ]

        for field in required_fields:
            if not adapter.get(field):
                logger.warning(
                    "validation_failed",
                    book_id=adapter.get("book_id"),
                    field=field,
                    reason="missing_required_field",
                )
                raise ValueError(f"Missing required field: {field}")

        # Validate price values
        price_incl = adapter.get("price_incl_tax")
        price_excl = adapter.get("price_excl_tax")

        if not isinstance(price_incl, Decimal) or price_incl < 0:
            raise ValueError(f"Invalid price_incl_tax: {price_incl}")

        if not isinstance(price_excl, Decimal) or price_excl < 0:
            raise ValueError(f"Invalid price_excl_tax: {price_excl}")

        # Validate rating
        rating = adapter.get("rating")
        if not isinstance(rating, int) or not 0 <= rating <= 5:
            raise ValueError(f"Invalid rating: {rating}")

        logger.debug("item_validated", book_id=adapter.get("book_id"))

        return item


class DuplicationCheckPipeline:
    """Check for duplicate books."""

    def __init__(self):
        self.seen_ids = set()

    def process_item(self, item, spider):
        """
        Check if book has been seen in current crawl.

        Args:
            item: Scraped item
            spider: Spider instance

        Returns:
            Item if not duplicate

        Raises:
            DropItem: If duplicate found
        """
        adapter = ItemAdapter(item)
        book_id = adapter.get("book_id")

        if book_id in self.seen_ids:
            logger.warning("duplicate_book_detected", book_id=book_id)
            raise ValueError(f"Duplicate book_id: {book_id}")

        self.seen_ids.add(book_id)

        return item


class ContentHashPipeline:
    """Generate content hash for change detection."""

    def process_item(self, item, spider):
        """
        Generate content hash from item data.

        Args:
            item: Scraped item
            spider: Spider instance

        Returns:
            Item with content_hash field
        """
        adapter = ItemAdapter(item)

        # Convert item to dict for hashing
        item_dict = dict(adapter)

        # Generate hash
        content_hash = generate_book_hash(item_dict)
        adapter["content_hash"] = content_hash

        logger.debug("content_hash_generated", book_id=adapter.get("book_id"))

        return item


class MongoDBPipeline:
    """Store items in MongoDB."""

    def open_spider(self, spider):
        """Initialize database connection when spider opens."""
        init_db()
        self.session_id = getattr(spider, "session_id", None)
        logger.info("mongodb_pipeline_opened", spider=spider.name)

    def close_spider(self, spider):
        """Clean up when spider closes."""
        logger.info(
            "mongodb_pipeline_closed",
            spider=spider.name,
            items_processed=getattr(self, "items_count", 0),
        )

    def process_item(self, item, spider):
        """
        Store item in MongoDB.

        Args:
            item: Scraped item
            spider: Spider instance

        Returns:
            Item after storage
        """
        adapter = ItemAdapter(item)

        book_id = adapter.get("book_id")
        content_hash = adapter.get("content_hash")

        # Check if book exists
        existing_book = BookRepository.find_by_id(book_id)

        if existing_book:
            # Check if content changed
            if existing_book.content_hash != content_hash:
                # Detect specific field changes
                self._detect_changes(existing_book, adapter)

                # Update book
                book_data = dict(adapter)
                BookRepository.upsert(book_data)

                logger.info("book_updated", book_id=book_id)
            else:
                logger.debug("book_unchanged", book_id=book_id)
        else:
            # Create new book
            book_data = dict(adapter)
            BookRepository.upsert(book_data)

            # Log as new book
            ChangeLogRepository.create(
                book_id=book_id,
                book_name=adapter.get("name"),
                change_type=ChangeType.NEW,
                session_id=self.session_id,
            )

            logger.info("book_created", book_id=book_id)

        return item

    def _detect_changes(self, existing_book: Book, new_item: ItemAdapter):
        """
        Detect and log specific field changes.

        Args:
            existing_book: Existing book from database
            new_item: New scraped item
        """
        book_id = new_item.get("book_id")
        book_name = new_item.get("name")

        # Check price changes
        if existing_book.price_incl_tax != new_item.get("price_incl_tax"):
            ChangeLogRepository.create(
                book_id=book_id,
                book_name=book_name,
                change_type=ChangeType.PRICE_CHANGE,
                field_changed="price_incl_tax",
                old_value=str(existing_book.price_incl_tax),
                new_value=str(new_item.get("price_incl_tax")),
                session_id=self.session_id,
            )

        # Check availability changes
        if existing_book.availability != new_item.get("availability"):
            ChangeLogRepository.create(
                book_id=book_id,
                book_name=book_name,
                change_type=ChangeType.AVAILABILITY_CHANGE,
                field_changed="availability",
                old_value=existing_book.availability,
                new_value=new_item.get("availability"),
                session_id=self.session_id,
            )

        # Check stock changes
        if existing_book.stock_count != new_item.get("stock_count"):
            ChangeLogRepository.create(
                book_id=book_id,
                book_name=book_name,
                change_type=ChangeType.UPDATED,
                field_changed="stock_count",
                old_value=str(existing_book.stock_count),
                new_value=str(new_item.get("stock_count")),
                session_id=self.session_id,
            )

        # Generic update for other fields
        ChangeLogRepository.create(
            book_id=book_id,
            book_name=book_name,
            change_type=ChangeType.UPDATED,
            session_id=self.session_id,
        )
