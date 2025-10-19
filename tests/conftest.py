"""Pytest configuration and shared fixtures."""

import pytest
from datetime import datetime
from decimal import Decimal


@pytest.fixture
def sample_book_data():
    """Provide sample book data for testing."""
    return {
        "name": "Test Book",
        "description": "A comprehensive test book description",
        "category": "Fiction",
        "price_excl_tax": Decimal("10.99"),
        "price_incl_tax": Decimal("12.99"),
        "availability": "In stock",
        "stock_count": 10,
        "num_reviews": 5,
        "rating": 4,
        "image_url": "https://example.com/image.jpg",
        "source_url": "https://example.com/book",
        "book_id": "test-book-123",
        "crawl_timestamp": datetime.now(),
        "status": "active",
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
    }


@pytest.fixture
def sample_books_list():
    """Provide a list of sample books for testing."""
    books = []
    for i in range(5):
        books.append({
            "name": f"Test Book {i}",
            "description": f"Description for test book {i}",
            "category": "Fiction" if i % 2 == 0 else "Non-Fiction",
            "price_excl_tax": Decimal(f"{10 + i}.99"),
            "price_incl_tax": Decimal(f"{12 + i}.99"),
            "availability": "In stock",
            "stock_count": 10 + i,
            "num_reviews": i,
            "rating": (i % 5) + 1,
            "image_url": f"https://example.com/image{i}.jpg",
            "source_url": f"https://example.com/book{i}",
            "book_id": f"test-book-{i}",
            "crawl_timestamp": datetime.now(),
            "status": "active",
            "created_at": datetime.now(),
            "updated_at": datetime.now(),
        })
    return books


@pytest.fixture
def mock_api_key():
    """Provide a mock API key for testing."""
    return {
        "key": "test_api_key_123456789",
        "name": "Test API Key",
        "is_active": True,
        "rate_limit": 100,
        "created_at": datetime.now(),
    }
