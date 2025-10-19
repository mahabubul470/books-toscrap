"""Unit tests for Pydantic schemas."""

from datetime import datetime
from decimal import Decimal

import pytest
from pydantic import ValidationError

from api.schemas.book import BookBase, BookResponse, BookListResponse


class TestBookBase:
    """Test BookBase schema validation."""

    def test_valid_book_base(self):
        """Test creating a valid BookBase."""
        book_data = {
            "name": "Test Book",
            "description": "A test book description",
            "category": "Fiction",
            "price_excl_tax": Decimal("10.99"),
            "price_incl_tax": Decimal("12.99"),
            "availability": "In stock",
            "stock_count": 10,
            "num_reviews": 5,
            "rating": 4,
            "image_url": "https://example.com/image.jpg",
            "source_url": "https://example.com/book",
        }
        
        book = BookBase(**book_data)
        
        assert book.name == "Test Book"
        assert book.price_excl_tax == Decimal("10.99")
        assert book.rating == 4

    def test_invalid_rating_too_high(self):
        """Test that rating > 5 raises validation error."""
        book_data = {
            "name": "Test Book",
            "category": "Fiction",
            "price_excl_tax": Decimal("10.99"),
            "price_incl_tax": Decimal("12.99"),
            "availability": "In stock",
            "rating": 6,  # Invalid
            "image_url": "https://example.com/image.jpg",
            "source_url": "https://example.com/book",
        }
        
        with pytest.raises(ValidationError):
            BookBase(**book_data)

    def test_invalid_negative_price(self):
        """Test that negative price raises validation error."""
        book_data = {
            "name": "Test Book",
            "category": "Fiction",
            "price_excl_tax": Decimal("-10.99"),  # Invalid
            "price_incl_tax": Decimal("12.99"),
            "availability": "In stock",
            "rating": 4,
            "image_url": "https://example.com/image.jpg",
            "source_url": "https://example.com/book",
        }
        
        with pytest.raises(ValidationError):
            BookBase(**book_data)

    def test_missing_required_field(self):
        """Test that missing required field raises validation error."""
        book_data = {
            "name": "Test Book",
            # Missing category
            "price_excl_tax": Decimal("10.99"),
            "price_incl_tax": Decimal("12.99"),
            "availability": "In stock",
            "rating": 4,
            "image_url": "https://example.com/image.jpg",
            "source_url": "https://example.com/book",
        }
        
        with pytest.raises(ValidationError):
            BookBase(**book_data)


class TestBookResponse:
    """Test BookResponse schema."""

    def test_valid_book_response(self):
        """Test creating a valid BookResponse."""
        book_data = {
            "name": "Test Book",
            "category": "Fiction",
            "price_excl_tax": Decimal("10.99"),
            "price_incl_tax": Decimal("12.99"),
            "availability": "In stock",
            "rating": 4,
            "image_url": "https://example.com/image.jpg",
            "source_url": "https://example.com/book",
            "book_id": "test-book-123",
            "crawl_timestamp": datetime.now(),
            "status": "active",
            "created_at": datetime.now(),
            "updated_at": datetime.now(),
        }
        
        book = BookResponse(**book_data)
        
        assert book.book_id == "test-book-123"
        assert book.status == "active"


class TestBookListResponse:
    """Test BookListResponse schema."""

    def test_valid_book_list_response(self):
        """Test creating a valid BookListResponse."""
        books = []
        for i in range(3):
            books.append({
                "name": f"Test Book {i}",
                "category": "Fiction",
                "price_excl_tax": Decimal("10.99"),
                "price_incl_tax": Decimal("12.99"),
                "availability": "In stock",
                "rating": 4,
                "image_url": "https://example.com/image.jpg",
                "source_url": "https://example.com/book",
                "book_id": f"test-book-{i}",
                "crawl_timestamp": datetime.now(),
                "status": "active",
                "created_at": datetime.now(),
                "updated_at": datetime.now(),
            })
        
        response = BookListResponse(
            books=[BookResponse(**book) for book in books],
            total=100,
            page=1,
            page_size=3,
            total_pages=34
        )
        
        assert len(response.books) == 3
        assert response.total == 100
        assert response.page == 1
        assert response.total_pages == 34

    def test_empty_book_list(self):
        """Test BookListResponse with no books."""
        response = BookListResponse(
            books=[],
            total=0,
            page=1,
            page_size=20,
            total_pages=0
        )
        
        assert len(response.books) == 0
        assert response.total == 0
