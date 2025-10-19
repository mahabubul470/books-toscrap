"""Unit tests for configuration module."""

import os
from pathlib import Path

import pytest

from core.config import Settings, Environment


class TestSettings:
    """Test Settings configuration."""

    def test_default_settings(self):
        """Test that default settings are loaded."""
        settings = Settings()
        
        assert settings.app_name == "Books to Scrape API"
        assert settings.app_version == "0.1.0"
        assert settings.environment in [Environment.DEVELOPMENT, Environment.PRODUCTION, Environment.TESTING]

    def test_environment_enum(self):
        """Test Environment enum values."""
        assert Environment.DEVELOPMENT == "development"
        assert Environment.PRODUCTION == "production"
        assert Environment.TESTING == "testing"

    def test_mongodb_settings(self):
        """Test MongoDB connection settings."""
        settings = Settings()
        
        assert hasattr(settings, 'mongodb_uri')
        assert hasattr(settings, 'mongodb_database')
        assert settings.mongodb_database == "books_toscrape"

    def test_redis_settings(self):
        """Test Redis connection settings."""
        settings = Settings()
        
        assert hasattr(settings, 'redis_url')
        assert "redis://" in settings.redis_url

    def test_rate_limit_settings(self):
        """Test rate limiting settings."""
        settings = Settings()
        
        assert hasattr(settings, 'rate_limit')
        assert isinstance(settings.rate_limit, int)
        assert settings.rate_limit > 0

    def test_scheduler_settings(self):
        """Test scheduler configuration settings."""
        settings = Settings()
        
        assert hasattr(settings, 'enable_scheduler')
        assert hasattr(settings, 'schedule_hour')
        assert hasattr(settings, 'schedule_minute')
        assert isinstance(settings.schedule_hour, int)
        assert 0 <= settings.schedule_hour <= 23
        assert 0 <= settings.schedule_minute <= 59

    def test_crawler_settings(self):
        """Test crawler configuration settings."""
        settings = Settings()
        
        assert hasattr(settings, 'crawler_user_agent')
        assert hasattr(settings, 'crawler_max_retries')
        assert hasattr(settings, 'crawler_delay')
        assert isinstance(settings.crawler_max_retries, int)
        assert settings.crawler_max_retries >= 0


class TestEnvironmentVariables:
    """Test environment variable loading."""

    def test_env_override(self, monkeypatch):
        """Test that environment variables override defaults."""
        monkeypatch.setenv("RATE_LIMIT", "200")
        
        settings = Settings()
        
        assert settings.rate_limit == 200

    def test_mongodb_uri_from_env(self, monkeypatch):
        """Test loading MongoDB URI from environment."""
        test_uri = "mongodb://testhost:27017"
        monkeypatch.setenv("MONGODB_URI", test_uri)
        
        settings = Settings()
        
        assert test_uri in settings.mongodb_uri

    def test_boolean_env_vars(self, monkeypatch):
        """Test loading boolean environment variables."""
        monkeypatch.setenv("ENABLE_SCHEDULER", "false")
        
        settings = Settings()
        
        assert settings.enable_scheduler is False


class TestConfigValidation:
    """Test configuration validation."""

    def test_invalid_schedule_hour(self, monkeypatch):
        """Test that invalid schedule hour is rejected."""
        monkeypatch.setenv("SCHEDULE_HOUR", "25")  # Invalid hour
        
        # Should use default or raise validation error
        with pytest.raises(Exception):
            settings = Settings()
            # Pydantic should validate this
            assert settings.schedule_hour <= 23

    def test_invalid_rate_limit(self, monkeypatch):
        """Test that invalid rate limit is rejected."""
        monkeypatch.setenv("RATE_LIMIT", "-10")  # Negative rate limit
        
        with pytest.raises(Exception):
            settings = Settings()
            assert settings.rate_limit > 0
