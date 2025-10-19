"""Unit tests for database repositories."""

from datetime import datetime
from decimal import Decimal

import pytest
from mongoengine import connect, disconnect

from database.repositories import BookRepository, CrawlMetadataRepository
from models.book import Book


@pytest.fixture(scope="function")
def mock_db():
    """Create a mock MongoDB connection for testing."""
    connect('mongoenginetest', host='mongomock://localhost', alias='test')
    yield
    disconnect(alias='test')


class TestBookRepository:
    """Test BookRepository methods."""

    def test_create_book(self, mock_db):
        """Test creating a book via repository."""
        book_data = {
            "book_id": "test-book-123",
            "name": "Test Book",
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
        assert book.book_id == "test-book-123"

    def test_get_by_book_id(self, mock_db):
        """Test retrieving a book by ID."""
        # Create a book first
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
        ).save()
        
        # Retrieve it
        found_book = BookRepository.get_by_book_id("test-book-123")
        
        assert found_book is not None
        assert found_book.book_id == "test-book-123"

    def test_get_nonexistent_book(self, mock_db):
        """Test retrieving a book that doesn't exist."""
        book = BookRepository.get_by_book_id("nonexistent-book")
        
        assert book is None

    def test_count_books(self, mock_db):
        """Test counting books."""
        # Create some books
        for i in range(5):
            Book(
                book_id=f"test-book-{i}",
                name=f"Test Book {i}",
                category="Fiction",
                price_excl_tax=Decimal("10.99"),
                price_incl_tax=Decimal("12.99"),
                availability="In stock",
                rating=4,
                image_url="https://example.com/image.jpg",
                source_url="https://example.com/book"
            ).save()
        
        count = BookRepository.count()
        
        assert count == 5

    def test_list_books_pagination(self, mock_db):
        """Test listing books with pagination."""
        # Create some books
        for i in range(10):
            Book(
                book_id=f"test-book-{i}",
                name=f"Test Book {i}",
                category="Fiction",
                price_excl_tax=Decimal("10.99"),
                price_incl_tax=Decimal("12.99"),
                availability="In stock",
                rating=4,
                image_url="https://example.com/image.jpg",
                source_url="https://example.com/book"
            ).save()
        
        # Get first page
        books = BookRepository.list(skip=0, limit=5)
        
        assert len(books) == 5

    def test_filter_by_category(self, mock_db):
        """Test filtering books by category."""
        # Create books with different categories
        Book(
            book_id="fiction-1",
            name="Fiction Book",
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
            name="Non-Fiction Book",
            category="Non-Fiction",
            price_excl_tax=Decimal("15.99"),
            price_incl_tax=Decimal("17.99"),
            availability="In stock",
            rating=5,
            image_url="https://example.com/image.jpg",
            source_url="https://example.com/book"
        ).save()
        
        fiction_count = BookRepository.count(category="Fiction")
        
        assert fiction_count == 1


class TestCrawlMetadataRepository:
    """Test CrawlMetadataRepository methods."""

    def test_create_metadata(self, mock_db):
        """Test creating crawl metadata."""
        session_id = "crawl_20250101_120000"
        
        metadata = CrawlMetadataRepository.create(session_id)
        
        assert metadata is not None
        assert metadata.session_id == session_id
        assert metadata.status == "pending"

    def test_get_latest_metadata(self, mock_db):
        """Test getting the latest crawl metadata."""
        # Create multiple metadata entries
        from models.crawl_metadata import CrawlMetadata
        
        CrawlMetadata(
            session_id="crawl_20250101_120000",
            status="completed",
            start_time=datetime(2025, 1, 1, 12, 0, 0)
        ).save()
        
        CrawlMetadata(
            session_id="crawl_20250102_120000",
            status="completed",
            start_time=datetime(2025, 1, 2, 12, 0, 0)
        ).save()
        
        latest = CrawlMetadataRepository.get_latest()
        
        assert latest is not None
        # Should get the most recent one
        assert latest.session_id == "crawl_20250102_120000"

    def test_complete_crawl(self, mock_db):
        """Test completing a crawl session."""
        from models.crawl_metadata import CrawlMetadata
        
        metadata = CrawlMetadata(
            session_id="crawl_20250101_120000",
            status="pending",
            start_time=datetime.now()
        ).save()
        
        # Complete it
        updated = CrawlMetadataRepository.complete(
            "crawl_20250101_120000",
            status="completed",
            total_books=100
        )
        
        assert updated.status == "completed"
        assert updated.total_books == 100
        assert updated.end_time is not None
