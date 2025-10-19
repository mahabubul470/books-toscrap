"""Integration tests for API endpoints."""

import pytest
from fastapi.testclient import TestClient

from api.main import app


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


@pytest.fixture
def api_key():
    """Return a test API key."""
    # This should be a valid test API key from the database
    return "test_api_key_123"


class TestHealthEndpoint:
    """Test health check endpoint."""

    def test_health_check(self, client):
        """Test that health endpoint returns 200."""
        response = client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data


class TestRootEndpoint:
    """Test root endpoint."""

    def test_root_endpoint(self, client):
        """Test that root endpoint returns API info."""
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
        assert "docs" in data


class TestBooksEndpoint:
    """Test books listing endpoint."""

    @pytest.mark.skip(reason="Requires valid API key from database")
    def test_list_books_without_auth(self, client):
        """Test that books endpoint requires authentication."""
        response = client.get("/books")
        
        assert response.status_code == 403  # Forbidden

    @pytest.mark.skip(reason="Requires valid API key from database")
    def test_list_books_with_auth(self, client, api_key):
        """Test listing books with valid API key."""
        response = client.get(
            "/books",
            headers={"X-API-Key": api_key}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "books" in data
        assert "total" in data
        assert "page" in data
        assert "page_size" in data
        assert "total_pages" in data

    @pytest.mark.skip(reason="Requires valid API key from database")
    def test_list_books_with_pagination(self, client, api_key):
        """Test books pagination."""
        response = client.get(
            "/books?page=1&page_size=10",
            headers={"X-API-Key": api_key}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["page"] == 1
        assert data["page_size"] == 10
        assert len(data["books"]) <= 10

    @pytest.mark.skip(reason="Requires valid API key from database")
    def test_list_books_with_category_filter(self, client, api_key):
        """Test filtering books by category."""
        response = client.get(
            "/books?category=Fiction",
            headers={"X-API-Key": api_key}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        if data["books"]:
            # All returned books should be Fiction
            for book in data["books"]:
                assert book["category"] == "Fiction"

    @pytest.mark.skip(reason="Requires valid API key from database")
    def test_list_books_with_price_filter(self, client, api_key):
        """Test filtering books by price range."""
        response = client.get(
            "/books?min_price=10&max_price=50",
            headers={"X-API-Key": api_key}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        if data["books"]:
            # All books should be within price range
            for book in data["books"]:
                price = float(book["price_incl_tax"])
                assert 10 <= price <= 50


class TestBookDetailEndpoint:
    """Test individual book detail endpoint."""

    @pytest.mark.skip(reason="Requires valid API key from database")
    def test_get_book_by_id(self, client, api_key):
        """Test getting a specific book by ID."""
        book_id = "test-book-123"
        response = client.get(
            f"/books/{book_id}",
            headers={"X-API-Key": api_key}
        )
        
        # Should return 200 if book exists, 404 if not
        assert response.status_code in [200, 404]

    @pytest.mark.skip(reason="Requires valid API key from database")
    def test_get_nonexistent_book(self, client, api_key):
        """Test getting a book that doesn't exist."""
        book_id = "nonexistent-book-999"
        response = client.get(
            f"/books/{book_id}",
            headers={"X-API-Key": api_key}
        )
        
        assert response.status_code == 404


class TestChangesEndpoint:
    """Test changes tracking endpoint."""

    @pytest.mark.skip(reason="Requires valid API key from database")
    def test_list_changes(self, client, api_key):
        """Test listing book changes."""
        response = client.get(
            "/changes",
            headers={"X-API-Key": api_key}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "changes" in data
        assert "total" in data
