"""Book model for MongoDB."""

from datetime import datetime

from mongoengine import (
    DateTimeField,
    DecimalField,
    Document,
    IntField,
    StringField,
    URLField,
)

from core.constants import BookStatus


class Book(Document):
    """Book document model."""

    # Unique identifier
    book_id = StringField(required=True, unique=True, max_length=200)

    # Book Information
    name = StringField(required=True, max_length=500)
    description = StringField()
    category = StringField(required=True, max_length=100)

    # Pricing
    price_excl_tax = DecimalField(required=True, precision=2, min_value=0)
    price_incl_tax = DecimalField(required=True, precision=2, min_value=0)

    # Availability
    availability = StringField(required=True, max_length=100)
    stock_count = IntField(default=0, min_value=0)

    # Ratings & Reviews
    num_reviews = IntField(default=0, min_value=0)
    rating = IntField(required=True, min_value=0, max_value=5)

    # Media
    image_url = URLField(required=True)

    # Metadata
    source_url = URLField(required=True)
    crawl_timestamp = DateTimeField(default=datetime.utcnow)
    status = StringField(
        default=BookStatus.ACTIVE.value,
        choices=[s.value for s in BookStatus],
    )

    # Raw Data & Hashing
    raw_html = StringField()  # Can be compressed
    content_hash = StringField(max_length=64)

    # Timestamps
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)

    meta = {
        "collection": "books",
        "indexes": [
            "book_id",
            "category",
            "rating",
            "price_incl_tax",
            "crawl_timestamp",
            "content_hash",
            {"fields": ["category", "-rating"]},
            {"fields": ["price_incl_tax", "-rating"]},
        ],
    }

    def save(self, *args, **kwargs):
        """Override save to update timestamp."""
        self.updated_at = datetime.utcnow()
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"Book(book_id={self.book_id}, name={self.name})"
