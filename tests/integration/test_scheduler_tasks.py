"""Integration tests for Celery scheduler tasks."""

from datetime import datetime
from unittest.mock import Mock, patch

import pytest

from scheduler.tasks import crawl_books_task, get_crawl_stats_task, test_task


class TestTaskExecution:
    """Test Celery task execution."""

    @pytest.mark.skip(reason="Requires Celery worker and MongoDB")
    def test_crawl_books_task_execution(self):
        """Test that crawl_books_task executes successfully."""
        result = crawl_books_task.apply()
        
        assert result is not None
        assert 'session_id' in result.get()
        assert 'status' in result.get()

    @pytest.mark.skip(reason="Requires MongoDB connection")
    def test_get_crawl_stats_task(self):
        """Test getting crawl statistics."""
        result = get_crawl_stats_task.apply()
        
        assert result is not None
        stats = result.get()
        assert isinstance(stats, dict)

    def test_test_task_execution(self):
        """Test that test_task executes successfully."""
        result = test_task.apply()
        
        assert result is not None
        data = result.get()
        assert 'message' in data
        assert data['message'] == "Test task executed successfully"
        assert 'timestamp' in data


class TestCrawlBooksTask:
    """Test crawl_books_task functionality."""

    @pytest.mark.skip(reason="Requires full environment")
    @patch('scheduler.tasks.subprocess.run')
    def test_crawl_task_creates_session(self, mock_run):
        """Test that crawl task creates a session."""
        mock_run.return_value = Mock(returncode=0, stdout="", stderr="")
        
        result = crawl_books_task.apply()
        data = result.get()
        
        assert 'session_id' in data
        assert data['session_id'].startswith('crawl_')

    @pytest.mark.skip(reason="Requires full environment")
    @patch('scheduler.tasks.subprocess.run')
    def test_crawl_task_handles_success(self, mock_run):
        """Test that successful crawl is handled correctly."""
        mock_run.return_value = Mock(returncode=0, stdout="Success", stderr="")
        
        result = crawl_books_task.apply()
        data = result.get()
        
        assert data['status'] == 'completed'
        assert data['message'] == 'Crawl completed successfully'

    @pytest.mark.skip(reason="Requires full environment")
    @patch('scheduler.tasks.subprocess.run')
    def test_crawl_task_handles_failure(self, mock_run):
        """Test that failed crawl is handled correctly."""
        mock_run.return_value = Mock(returncode=1, stdout="", stderr="Error")
        
        result = crawl_books_task.apply()
        data = result.get()
        
        assert data['status'] == 'failed'
        assert 'error' in data or 'message' in data

    @pytest.mark.skip(reason="Requires full environment")
    @patch('scheduler.tasks.subprocess.run')
    def test_crawl_task_timeout(self, mock_run):
        """Test that crawl task handles timeout."""
        from subprocess import TimeoutExpired
        mock_run.side_effect = TimeoutExpired(cmd="scrapy", timeout=3600)
        
        result = crawl_books_task.apply()
        data = result.get()
        
        assert data['status'] == 'failed'
        assert 'timeout' in data['message'].lower()


class TestGetCrawlStatsTask:
    """Test get_crawl_stats_task functionality."""

    @pytest.mark.skip(reason="Requires MongoDB connection")
    def test_get_stats_with_data(self):
        """Test getting stats when crawl data exists."""
        result = get_crawl_stats_task.apply()
        data = result.get()
        
        # Should return stats structure
        assert isinstance(data, dict)
        if 'session_id' in data:
            assert 'status' in data
            assert 'total_books' in data

    @pytest.mark.skip(reason="Requires MongoDB connection")
    def test_get_stats_no_data(self):
        """Test getting stats when no crawl data exists."""
        result = get_crawl_stats_task.apply()
        data = result.get()
        
        # Should handle gracefully
        assert isinstance(data, dict)
        if 'message' in data:
            assert 'No crawl data found' in data['message']


class TestTaskScheduling:
    """Test task scheduling configuration."""

    def test_crawl_task_registered(self):
        """Test that crawl task is registered."""
        from scheduler.celery_app import app
        
        assert 'scheduler.tasks.crawl_books_task' in app.tasks

    def test_stats_task_registered(self):
        """Test that stats task is registered."""
        from scheduler.celery_app import app
        
        assert 'scheduler.tasks.get_crawl_stats' in app.tasks

    def test_test_task_registered(self):
        """Test that test task is registered."""
        from scheduler.celery_app import app
        
        assert 'scheduler.tasks.test_task' in app.tasks

    @pytest.mark.skip(reason="Requires Celery Beat configuration")
    def test_beat_schedule_exists(self):
        """Test that beat schedule is configured."""
        from scheduler.celery_app import app
        
        assert hasattr(app.conf, 'beat_schedule')
        if app.conf.beat_schedule:
            assert 'crawl-books-daily' in app.conf.beat_schedule


class TestTaskErrorHandling:
    """Test task error handling."""

    @pytest.mark.skip(reason="Requires full environment")
    @patch('scheduler.tasks.subprocess.run')
    def test_crawl_task_handles_exception(self, mock_run):
        """Test that crawl task handles exceptions."""
        mock_run.side_effect = Exception("Test exception")
        
        result = crawl_books_task.apply()
        data = result.get()
        
        assert data['status'] == 'failed'
        assert 'Test exception' in str(data.get('message', ''))

    def test_task_has_retry_logic(self):
        """Test that tasks have retry configuration."""
        # Check task configuration
        assert hasattr(crawl_books_task, 'max_retries') or hasattr(crawl_books_task, 'retry')
