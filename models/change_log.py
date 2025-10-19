"""ChangeLog model for tracking book changes."""

from datetime import datetime

from mongoengine import DateTimeField, Document, StringField

from core.constants import ChangeType


class ChangeLog(Document):
    """Change log document model."""

    book_id = StringField(required=True, max_length=200)
    book_name = StringField(max_length=500)

    change_type = StringField(
        required=True,
        choices=[c.value for c in ChangeType],
    )

    field_changed = StringField(max_length=100)
    old_value = StringField()
    new_value = StringField()

    timestamp = DateTimeField(default=datetime.utcnow)
    crawl_session_id = StringField(max_length=100)

    meta = {
        "collection": "change_logs",
        "indexes": [
            "book_id",
            "change_type",
            "-timestamp",
            {"fields": ["book_id", "-timestamp"]},
        ],
    }

    def __str__(self):
        return f"ChangeLog(book_id={self.book_id}, type={self.change_type})"
