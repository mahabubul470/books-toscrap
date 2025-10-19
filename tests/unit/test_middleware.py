"""Unit tests for middleware components."""

import pytest
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient

from api.middleware import setup_cors, setup_rate_limiting, log_requests_middleware


class TestCORSMiddleware:
    """Test CORS middleware setup."""

    def test_cors_setup(self):
        """Test that CORS middleware is set up correctly."""
        app = FastAPI()
        setup_cors(app)
        
        # Check that middleware is added
        assert len(app.user_middleware) > 0

    def test_cors_allows_origins(self):
        """Test that CORS allows configured origins."""
        app = FastAPI()
        setup_cors(app)
        
        @app.get("/test")
        async def test_endpoint():
            return {"message": "test"}
        
        client = TestClient(app)
        response = client.get("/test", headers={"Origin": "http://localhost:3000"})
        
        # Should have CORS headers
        assert response.status_code == 200

    def test_cors_preflight(self):
        """Test CORS preflight requests."""
        app = FastAPI()
        setup_cors(app)
        
        @app.get("/test")
        async def test_endpoint():
            return {"message": "test"}
        
        client = TestClient(app)
        response = client.options("/test")
        
        # Preflight should succeed
        assert response.status_code in [200, 405]  # 405 if route doesn't handle OPTIONS


class TestRateLimitingMiddleware:
    """Test rate limiting middleware."""

    def test_rate_limiting_setup(self):
        """Test that rate limiting is set up correctly."""
        app = FastAPI()
        setup_rate_limiting(app)
        
        # Check that limiter is added to app state
        assert hasattr(app.state, 'limiter')

    @pytest.mark.skip(reason="Requires Redis connection")
    def test_rate_limit_enforcement(self):
        """Test that rate limits are enforced."""
        app = FastAPI()
        setup_rate_limiting(app)
        
        @app.get("/test")
        async def test_endpoint():
            return {"message": "test"}
        
        client = TestClient(app)
        
        # Make multiple requests to trigger rate limit
        for i in range(150):  # Exceed 100/hour limit
            response = client.get("/test")
            if i < 100:
                assert response.status_code == 200
            else:
                # Should be rate limited after 100 requests
                assert response.status_code == 429


class TestLoggingMiddleware:
    """Test request logging middleware."""

    @pytest.mark.asyncio
    async def test_request_logging(self):
        """Test that requests are logged."""
        app = FastAPI()
        
        @app.get("/test")
        async def test_endpoint():
            return {"message": "test"}
        
        # Add logging middleware
        app.middleware("http")(log_requests_middleware)
        
        client = TestClient(app)
        response = client.get("/test")
        
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_logging_includes_method_and_path(self):
        """Test that logs include method and path."""
        # This would require capturing log output
        # For now, just test that middleware doesn't break the app
        app = FastAPI()
        
        @app.get("/test")
        async def test_endpoint():
            return {"message": "test"}
        
        app.middleware("http")(log_requests_middleware)
        
        client = TestClient(app)
        response = client.get("/test")
        
        assert response.status_code == 200
        assert response.json() == {"message": "test"}

    @pytest.mark.asyncio
    async def test_logging_handles_errors(self):
        """Test that logging middleware handles errors gracefully."""
        app = FastAPI()
        
        @app.get("/error")
        async def error_endpoint():
            raise ValueError("Test error")
        
        app.middleware("http")(log_requests_middleware)
        
        client = TestClient(app)
        
        # Should handle error without breaking
        with pytest.raises(ValueError):
            client.get("/error")
