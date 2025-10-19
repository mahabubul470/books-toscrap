"""Book Pydantic schemas."""

from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field, HttpUrl


class BookBase(BaseModel):
    """Base book schema."""

    name: str = Field(..., max_length=500)
    description: Optional[str] = None
    category: str = Field(..., max_length=100)
    price_excl_tax: Decimal = Field(..., ge=0)
    price_incl_tax: Decimal = Field(..., ge=0)
    availability: str = Field(..., max_length=100)
    stock_count: int = Field(default=0, ge=0)
    num_reviews: int = Field(default=0, ge=0)
    rating: int = Field(..., ge=0, le=5)
    image_url: HttpUrl
    source_url: HttpUrl


class BookResponse(BookBase):
    """Book response schema."""

    book_id: str
    crawl_timestamp: datetime
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class BookDetailResponse(BookResponse):
    """Detailed book response with additional fields."""

    raw_html: Optional[str] = None
    content_hash: str


class BookListResponse(BaseModel):
    """Paginated book list response."""

    books: list[BookResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class BookCreate(BookBase):
    """Book creation schema."""

    book_id: str
    content_hash: Optional[str] = None
    raw_html: Optional[str] = None
