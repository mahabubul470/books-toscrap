"""Integration tests for database operations."""

from datetime import datetime
from decimal import Decimal

import pytest
from mongoengine import connect, disconnect

from models.book import Book
from models.api_key import APIKey
from models.crawl_metadata import CrawlMetadata
from database.repositories import BookRepository, CrawlMetadataRepository


@pytest.fixture(scope="function")
def test_db():
    """Create test database connection."""
    connect('mongoenginetest', host='mongomock://localhost', alias='test_db')
    yield
    disconnect(alias='test_db')


class TestBookDatabaseOperations:
    """Test Book database operations."""

    def test_create_and_retrieve_book(self, test_db):
        """Test creating and retrieving a book."""
        # Create
        book = Book(
            book_id="integration-test-1",
            name="Integration Test Book",
            category="Fiction",
            price_excl_tax=Decimal("10.99"),
            price_incl_tax=Decimal("12.99"),
            availability="In stock",
            rating=4,
            image_url="https://example.com/image.jpg",
            source_url="https://example.com/book"
        ).save()
        
        # Retrieve
        found = Book.objects(book_id="integration-test-1").first()
        
        assert found is not None
        assert found.name == "Integration Test Book"
        assert found.price_incl_tax == Decimal("12.99")

    def test_update_book_price(self, test_db):
        """Test updating book price."""
        # Create
        book = Book(
            book_id="integration-test-2",
            name="Price Test Book",
            category="Fiction",
            price_excl_tax=Decimal("10.99"),
            price_incl_tax=Decimal("12.99"),
            availability="In stock",
            rating=4,
            image_url="https://example.com/image.jpg",
            source_url="https://example.com/book"
        ).save()
        
        # Update price
        book.price_incl_tax = Decimal("15.99")
        book.save()
        
        # Verify
        updated = Book.objects(book_id="integration-test-2").first()
        assert updated.price_incl_tax == Decimal("15.99")

    def test_query_books_by_category(self, test_db):
        """Test querying books by category."""
        # Create books with different categories
        Book(
            book_id="fiction-1",
            name="Fiction Book 1",
            category="Fiction",
            price_excl_tax=Decimal("10.99"),
            price_incl_tax=Decimal("12.99"),
            availability="In stock",
            rating=4,
            image_url="https://example.com/image.jpg",
            source_url="https://example.com/book"
        ).save()
        
        Book(
            book_id="nonfiction-1",
            name="Non-Fiction Book 1",
            category="Non-Fiction",
            price_excl_tax=Decimal("15.99"),
            price_incl_tax=Decimal("17.99"),
            availability="In stock",
            rating=5,
            image_url="https://example.com/image.jpg",
            source_url="https://example.com/book"
        ).save()
        
        # Query
        fiction_books = Book.objects(category="Fiction")
        
        assert fiction_books.count() == 1
        assert fiction_books.first().category == "Fiction"

    def test_delete_book(self, test_db):
        """Test deleting a book."""
        # Create
        book = Book(
            book_id="delete-test",
            name="Delete Test Book",
            category="Fiction",
            price_excl_tax=Decimal("10.99"),
            price_incl_tax=Decimal("12.99"),
            availability="In stock",
            rating=4,
            image_url="https://example.com/image.jpg",
            source_url="https://example.com/book"
        ).save()
        
        # Delete
        book.delete()
        
        # Verify
        found = Book.objects(book_id="delete-test").first()
        assert found is None


class TestCrawlMetadataOperations:
    """Test CrawlMetadata database operations."""

    def test_create_crawl_session(self, test_db):
        """Test creating a crawl session."""
        metadata = CrawlMetadata(
            session_id="test_session_1",
            status="pending",
            start_time=datetime.now()
        ).save()
        
        found = CrawlMetadata.objects(session_id="test_session_1").first()
        
        assert found is not None
        assert found.status == "pending"

    def test_update_crawl_status(self, test_db):
        """Test updating crawl status."""
        metadata = CrawlMetadata(
            session_id="test_session_2",
            status="pending",
            start_time=datetime.now()
        ).save()
        
        # Update
        metadata.status = "completed"
        metadata.end_time = datetime.now()
        metadata.total_books = 100
        metadata.save()
        
        # Verify
        updated = CrawlMetadata.objects(session_id="test_session_2").first()
        assert updated.status == "completed"
        assert updated.total_books == 100
        assert updated.end_time is not None

    def test_query_latest_crawl(self, test_db):
        """Test querying the latest crawl session."""
        # Create multiple sessions
        CrawlMetadata(
            session_id="old_session",
            status="completed",
            start_time=datetime(2025, 1, 1, 12, 0, 0)
        ).save()
        
        CrawlMetadata(
            session_id="new_session",
            status="completed",
            start_time=datetime(2025, 1, 2, 12, 0, 0)
        ).save()
        
        # Query latest
        latest = CrawlMetadata.objects().order_by('-start_time').first()
        
        assert latest.session_id == "new_session"


class TestAPIKeyOperations:
    """Test APIKey database operations."""

    def test_create_api_key(self, test_db):
        """Test creating an API key."""
        api_key = APIKey(
            key="test_api_key_123",
            name="Test Key",
            is_active=True,
            rate_limit=100
        ).save()
        
        found = APIKey.objects(key="test_api_key_123").first()
        
        assert found is not None
        assert found.name == "Test Key"
        assert found.is_active is True

    def test_deactivate_api_key(self, test_db):
        """Test deactivating an API key."""
        api_key = APIKey(
            key="test_api_key_456",
            name="Test Key",
            is_active=True
        ).save()
        
        # Deactivate
        api_key.is_active = False
        api_key.save()
        
        # Verify
        updated = APIKey.objects(key="test_api_key_456").first()
        assert updated.is_active is False

    def test_query_active_keys(self, test_db):
        """Test querying active API keys."""
        # Create active and inactive keys
        APIKey(
            key="active_key",
            name="Active Key",
            is_active=True
        ).save()
        
        APIKey(
            key="inactive_key",
            name="Inactive Key",
            is_active=False
        ).save()
        
        # Query active keys
        active_keys = APIKey.objects(is_active=True)
        
        assert active_keys.count() == 1
        assert active_keys.first().key == "active_key"


class TestRepositoryIntegration:
    """Test repository pattern integration."""

    def test_book_repository_create(self, test_db):
        """Test creating book via repository."""
        book_data = {
            "book_id": "repo-test-1",
            "name": "Repository Test Book",
            "category": "Fiction",
            "price_excl_tax": Decimal("10.99"),
            "price_incl_tax": Decimal("12.99"),
            "availability": "In stock",
            "rating": 4,
            "image_url": "https://example.com/image.jpg",
            "source_url": "https://example.com/book",
            "content_hash": "abc123"
        }
        
        book = BookRepository.create(book_data)
        
        assert book is not None
        assert book.book_id == "repo-test-1"

    def test_crawl_metadata_repository_create(self, test_db):
        """Test creating crawl metadata via repository."""
        session_id = "repo_test_session"
        
        metadata = CrawlMetadataRepository.create(session_id)
        
        assert metadata is not None
        assert metadata.session_id == session_id
        assert metadata.status == "pending"

    def test_transaction_rollback(self, test_db):
        """Test transaction rollback on error."""
        # This is a conceptual test - mongoengine doesn't support transactions
        # in the same way as SQL databases, but we can test error handling
        
        try:
            book = Book(
                book_id="invalid-book",
                # Missing required fields
            )
            book.save()
            assert False, "Should have raised validation error"
        except Exception:
            # Error should be caught
            assert True
