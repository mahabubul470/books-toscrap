"""Unit tests for Scrapy items."""

from decimal import Decimal

import pytest

from crawler.items import BookItem


class TestBookItem:
    """Test BookItem class."""

    def test_create_book_item(self):
        """Test creating a BookItem."""
        item = BookItem()
        
        item['book_id'] = 'test-book-123'
        item['name'] = 'Test Book'
        item['category'] = 'Fiction'
        item['price_excl_tax'] = '10.99'
        item['price_incl_tax'] = '12.99'
        item['availability'] = 'In stock'
        item['rating'] = 4
        
        assert item['book_id'] == 'test-book-123'
        assert item['name'] == 'Test Book'
        assert item['rating'] == 4

    def test_book_item_fields(self):
        """Test that BookItem has required fields."""
        item = BookItem()
        
        # Check that key fields are defined
        assert 'book_id' in item.fields
        assert 'name' in item.fields
        assert 'category' in item.fields
        assert 'price_excl_tax' in item.fields
        assert 'price_incl_tax' in item.fields
        assert 'availability' in item.fields
        assert 'rating' in item.fields
        assert 'image_url' in item.fields
        assert 'source_url' in item.fields

    def test_book_item_optional_fields(self):
        """Test that BookItem can handle optional fields."""
        item = BookItem()
        
        item['book_id'] = 'test-book-123'
        item['name'] = 'Test Book'
        # description is optional
        item['description'] = 'A test book description'
        
        assert item.get('description') == 'A test book description'

    def test_book_item_dict_conversion(self):
        """Test converting BookItem to dict."""
        item = BookItem()
        
        item['book_id'] = 'test-book-123'
        item['name'] = 'Test Book'
        item['category'] = 'Fiction'
        
        item_dict = dict(item)
        
        assert isinstance(item_dict, dict)
        assert item_dict['book_id'] == 'test-book-123'
        assert item_dict['name'] == 'Test Book'

    def test_book_item_missing_field(self):
        """Test accessing missing field in BookItem."""
        item = BookItem()
        
        # Accessing undefined field should return None or raise KeyError
        with pytest.raises(KeyError):
            _ = item['nonexistent_field']

    def test_book_item_serialization(self):
        """Test that BookItem can be serialized."""
        item = BookItem()
        
        item['book_id'] = 'test-book-123'
        item['name'] = 'Test Book'
        item['category'] = 'Fiction'
        item['price_excl_tax'] = '10.99'
        item['price_incl_tax'] = '12.99'
        item['availability'] = 'In stock'
        item['stock_count'] = 10
        item['num_reviews'] = 5
        item['rating'] = 4
        item['image_url'] = 'https://example.com/image.jpg'
        item['source_url'] = 'https://example.com/book'
        
        # Should be able to convert to dict for serialization
        item_dict = dict(item)
        assert len(item_dict) > 0
