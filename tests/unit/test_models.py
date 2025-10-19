"""Unit tests for MongoDB models."""

from datetime import datetime
from decimal import Decimal

import pytest
from mongoengine import connect, disconnect

from models.book import Book
from models.api_key import APIKey
from models.crawl_metadata import CrawlMetadata
from models.change_log import ChangeLog


@pytest.fixture(scope="function")
def mock_db():
    """Create a mock MongoDB connection for testing."""
    connect('mongoenginetest', host='mongomock://localhost', alias='test')
    yield
    disconnect(alias='test')


class TestBookModel:
    """Test Book model."""

    def test_create_book(self, mock_db):
        """Test creating a book document."""
        book = Book(
            book_id="test-book-123",
            name="Test Book",
            category="Fiction",
            price_excl_tax=Decimal("10.99"),
            price_incl_tax=Decimal("12.99"),
            availability="In stock",
            rating=4,
            image_url="https://example.com/image.jpg",
            source_url="https://example.com/book"
        )
        
        assert book.book_id == "test-book-123"
        assert book.name == "Test Book"
        assert book.rating == 4

    def test_book_str_representation(self, mock_db):
        """Test book string representation."""
        book = Book(
            book_id="test-book-123",
            name="Test Book",
            category="Fiction",
            price_excl_tax=Decimal("10.99"),
            price_incl_tax=Decimal("12.99"),
            availability="In stock",
            rating=4,
            image_url="https://example.com/image.jpg",
            source_url="https://example.com/book"
        )
        
        str_repr = str(book)
        assert "Test Book" in str_repr or "test-book-123" in str_repr

    def test_book_required_fields(self, mock_db):
        """Test that required fields are enforced."""
        # Missing required field should raise ValidationError
        with pytest.raises(Exception):  # mongoengine ValidationError
            book = Book(
                name="Test Book",
                # Missing book_id, category, prices, etc.
            )
            book.validate()

    def test_book_price_precision(self, mock_db):
        """Test that prices maintain decimal precision."""
        book = Book(
            book_id="test-book-123",
            name="Test Book",
            category="Fiction",
            price_excl_tax=Decimal("10.99"),
            price_incl_tax=Decimal("12.99"),
            availability="In stock",
            rating=4,
            image_url="https://example.com/image.jpg",
            source_url="https://example.com/book"
        )
        
        assert book.price_excl_tax == Decimal("10.99")
        assert book.price_incl_tax == Decimal("12.99")


class TestAPIKeyModel:
    """Test APIKey model."""

    def test_create_api_key(self, mock_db):
        """Test creating an API key document."""
        api_key = APIKey(
            key="test_key_123",
            name="Test Key",
            is_active=True,
            rate_limit=100
        )
        
        assert api_key.key == "test_key_123"
        assert api_key.name == "Test Key"
        assert api_key.is_active is True
        assert api_key.rate_limit == 100

    def test_api_key_default_values(self, mock_db):
        """Test API key default values."""
        api_key = APIKey(
            key="test_key_123",
            name="Test Key"
        )
        
        assert api_key.is_active is True  # Default value
        assert api_key.rate_limit == 100  # Default value

    def test_api_key_deactivation(self, mock_db):
        """Test deactivating an API key."""
        api_key = APIKey(
            key="test_key_123",
            name="Test Key",
            is_active=True
        )
        
        api_key.is_active = False
        assert api_key.is_active is False


class TestCrawlMetadataModel:
    """Test CrawlMetadata model."""

    def test_create_crawl_metadata(self, mock_db):
        """Test creating crawl metadata."""
        metadata = CrawlMetadata(
            session_id="crawl_20250101_120000",
            status="pending",
            start_time=datetime.now()
        )
        
        assert metadata.session_id == "crawl_20250101_120000"
        assert metadata.status == "pending"
        assert metadata.start_time is not None

    def test_crawl_metadata_counters(self, mock_db):
        """Test crawl metadata counters."""
        metadata = CrawlMetadata(
            session_id="crawl_20250101_120000",
            status="completed",
            total_books=100,
            new_books=10,
            updated_books=90,
            failed_books=5
        )
        
        assert metadata.total_books == 100
        assert metadata.new_books == 10
        assert metadata.updated_books == 90
        assert metadata.failed_books == 5

    def test_crawl_metadata_status_update(self, mock_db):
        """Test updating crawl metadata status."""
        metadata = CrawlMetadata(
            session_id="crawl_20250101_120000",
            status="pending",
            start_time=datetime.now()
        )
        
        metadata.status = "completed"
        metadata.end_time = datetime.now()
        
        assert metadata.status == "completed"
        assert metadata.end_time is not None


class TestChangeLogModel:
    """Test ChangeLog model."""

    def test_create_change_log(self, mock_db):
        """Test creating a change log entry."""
        change_log = ChangeLog(
            book_id="test-book-123",
            session_id="crawl_20250101_120000",
            change_type="price",
            old_value={"price": "10.99"},
            new_value={"price": "12.99"}
        )
        
        assert change_log.book_id == "test-book-123"
        assert change_log.change_type == "price"
        assert change_log.old_value["price"] == "10.99"
        assert change_log.new_value["price"] == "12.99"

    def test_change_log_timestamp(self, mock_db):
        """Test that change log has timestamp."""
        change_log = ChangeLog(
            book_id="test-book-123",
            session_id="crawl_20250101_120000",
            change_type="availability"
        )
        
        # timestamp should be set automatically
        assert hasattr(change_log, 'timestamp') or hasattr(change_log, 'created_at')
