"""APIKey model for API authentication."""

from datetime import datetime

from mongoengine import BooleanField, DateTimeField, Document, IntField, StringField


class APIKey(Document):
    """API key document model."""

    key = StringField(required=True, unique=True, max_length=100)
    name = StringField(max_length=200)

    is_active = BooleanField(default=True)

    # Rate limiting
    rate_limit = IntField(default=100)  # requests per hour

    # Usage tracking
    total_requests = IntField(default=0)
    last_used = DateTimeField()

    # Timestamps
    created_at = DateTimeField(default=datetime.utcnow)
    expires_at = DateTimeField()

    meta = {
        "collection": "api_keys",
        "indexes": ["key", "is_active"],
    }

    def __str__(self):
        return f"APIKey(name={self.name}, active={self.is_active})"
