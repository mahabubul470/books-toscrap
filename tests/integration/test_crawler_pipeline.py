"""Integration tests for Scrapy crawler pipeline."""

import pytest
from decimal import Decimal
from datetime import datetime

from crawler.items import BookItem
from crawler.pipelines import (
    ValidationPipeline,
    DuplicatesPipeline,
    MongoDBPipeline,
    ChangeDetectionPipeline
)


class TestValidationPipeline:
    """Test ValidationPipeline."""

    def test_valid_item_passes(self):
        """Test that valid items pass validation."""
        pipeline = ValidationPipeline()
        
        item = BookItem()
        item['book_id'] = 'test-book-123'
        item['name'] = 'Test Book'
        item['category'] = 'Fiction'
        item['price_excl_tax'] = '10.99'
        item['price_incl_tax'] = '12.99'
        item['availability'] = 'In stock'
        item['rating'] = 4
        item['image_url'] = 'https://example.com/image.jpg'
        item['source_url'] = 'https://example.com/book'
        
        # Should not raise any exception
        result = pipeline.process_item(item, None)
        assert result is not None

    def test_missing_required_field(self):
        """Test that items missing required fields are rejected."""
        pipeline = ValidationPipeline()
        
        item = BookItem()
        item['name'] = 'Test Book'
        # Missing book_id
        
        # Should raise DropItem or similar
        from scrapy.exceptions import DropItem
        with pytest.raises(DropItem):
            pipeline.process_item(item, None)

    def test_invalid_price_format(self):
        """Test that invalid price format is rejected."""
        pipeline = ValidationPipeline()
        
        item = BookItem()
        item['book_id'] = 'test-book-123'
        item['name'] = 'Test Book'
        item['category'] = 'Fiction'
        item['price_excl_tax'] = 'invalid'  # Invalid price
        item['price_incl_tax'] = '12.99'
        item['availability'] = 'In stock'
        item['rating'] = 4
        item['image_url'] = 'https://example.com/image.jpg'
        item['source_url'] = 'https://example.com/book'
        
        from scrapy.exceptions import DropItem
        with pytest.raises(DropItem):
            pipeline.process_item(item, None)

    def test_invalid_rating(self):
        """Test that invalid rating is rejected."""
        pipeline = ValidationPipeline()
        
        item = BookItem()
        item['book_id'] = 'test-book-123'
        item['name'] = 'Test Book'
        item['category'] = 'Fiction'
        item['price_excl_tax'] = '10.99'
        item['price_incl_tax'] = '12.99'
        item['availability'] = 'In stock'
        item['rating'] = 6  # Invalid rating (should be 0-5)
        item['image_url'] = 'https://example.com/image.jpg'
        item['source_url'] = 'https://example.com/book'
        
        from scrapy.exceptions import DropItem
        with pytest.raises(DropItem):
            pipeline.process_item(item, None)


class TestDuplicatesPipeline:
    """Test DuplicatesPipeline."""

    def test_first_item_passes(self):
        """Test that first occurrence of item passes."""
        pipeline = DuplicatesPipeline()
        
        item = BookItem()
        item['book_id'] = 'test-book-123'
        item['name'] = 'Test Book'
        
        result = pipeline.process_item(item, None)
        assert result is not None

    def test_duplicate_item_dropped(self):
        """Test that duplicate items are dropped."""
        pipeline = DuplicatesPipeline()
        
        item1 = BookItem()
        item1['book_id'] = 'test-book-123'
        item1['name'] = 'Test Book'
        
        item2 = BookItem()
        item2['book_id'] = 'test-book-123'
        item2['name'] = 'Test Book'
        
        # First should pass
        result1 = pipeline.process_item(item1, None)
        assert result1 is not None
        
        # Second should be dropped
        from scrapy.exceptions import DropItem
        with pytest.raises(DropItem):
            pipeline.process_item(item2, None)


@pytest.mark.skip(reason="Requires MongoDB connection")
class TestMongoDBPipeline:
    """Test MongoDBPipeline."""

    def test_save_new_book(self):
        """Test saving a new book to MongoDB."""
        pipeline = MongoDBPipeline()
        
        item = BookItem()
        item['book_id'] = 'test-book-new'
        item['name'] = 'New Test Book'
        item['category'] = 'Fiction'
        item['price_excl_tax'] = '10.99'
        item['price_incl_tax'] = '12.99'
        item['availability'] = 'In stock'
        item['rating'] = 4
        item['image_url'] = 'https://example.com/image.jpg'
        item['source_url'] = 'https://example.com/book'
        
        # Should save successfully
        result = pipeline.process_item(item, None)
        assert result is not None

    def test_update_existing_book(self):
        """Test updating an existing book."""
        pipeline = MongoDBPipeline()
        
        # Create initial item
        item1 = BookItem()
        item1['book_id'] = 'test-book-update'
        item1['name'] = 'Test Book'
        item1['price_incl_tax'] = '10.99'
        
        pipeline.process_item(item1, None)
        
        # Update with new price
        item2 = BookItem()
        item2['book_id'] = 'test-book-update'
        item2['name'] = 'Test Book'
        item2['price_incl_tax'] = '12.99'
        
        result = pipeline.process_item(item2, None)
        assert result is not None


@pytest.mark.skip(reason="Requires MongoDB connection")
class TestChangeDetectionPipeline:
    """Test ChangeDetectionPipeline."""

    def test_detect_price_change(self):
        """Test detecting price changes."""
        pipeline = ChangeDetectionPipeline()
        
        # Simulate existing book
        item = BookItem()
        item['book_id'] = 'test-book-price-change'
        item['name'] = 'Test Book'
        item['price_incl_tax'] = '15.99'  # Changed price
        
        # Should detect the change
        result = pipeline.process_item(item, None)
        assert result is not None

    def test_detect_availability_change(self):
        """Test detecting availability changes."""
        pipeline = ChangeDetectionPipeline()
        
        item = BookItem()
        item['book_id'] = 'test-book-avail-change'
        item['name'] = 'Test Book'
        item['availability'] = 'Out of stock'  # Changed availability
        
        result = pipeline.process_item(item, None)
        assert result is not None

    def test_no_change_detected(self):
        """Test when no changes are detected."""
        pipeline = ChangeDetectionPipeline()
        
        item = BookItem()
        item['book_id'] = 'test-book-no-change'
        item['name'] = 'Test Book'
        item['price_incl_tax'] = '10.99'  # Same price
        
        result = pipeline.process_item(item, None)
        assert result is not None
