"""Book endpoints."""

import math
from typing import Optional

from fastapi import APIRouter, Depends, Query

from api.auth import verify_api_key
from api.exceptions import BookNotFoundError
from api.schemas.book import BookDetailResponse, BookListResponse, BookResponse
from api.schemas.common import PaginationParams
from core.logging import get_logger
from database.repositories import BookRepository

logger = get_logger(__name__)

router = APIRouter(prefix="/books", tags=["books"])


@router.get("", response_model=BookListResponse)
async def list_books(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    category: Optional[str] = Query(None, description="Filter by category"),
    min_price: Optional[float] = Query(None, ge=0, description="Minimum price"),
    max_price: Optional[float] = Query(None, ge=0, description="Maximum price"),
    rating: Optional[int] = Query(None, ge=0, le=5, description="Filter by rating"),
    sort_by: str = Query("-created_at", description="Sort field"),
    api_key: str = Depends(verify_api_key),
):
    """
    List books with filtering and pagination.

    - **page**: Page number (starts from 1)
    - **page_size**: Number of items per page (max 100)
    - **category**: Filter by book category
    - **min_price**: Minimum price filter
    - **max_price**: Maximum price filter
    - **rating**: Filter by rating (0-5)
    - **sort_by**: Sort field (rating, price_incl_tax, num_reviews, created_at)
    """
    skip = (page - 1) * page_size

    # Get total count
    total = BookRepository.count(
        category=category,
        min_price=min_price,
        max_price=max_price,
        rating=rating,
    )

    # Get books
    books = BookRepository.find_all(
        skip=skip,
        limit=page_size,
        category=category,
        min_price=min_price,
        max_price=max_price,
        rating=rating,
        sort_by=sort_by,
    )

    # Convert to response models
    book_responses = [
        BookResponse(
            book_id=book.book_id,
            name=book.name,
            description=book.description,
            category=book.category,
            price_excl_tax=book.price_excl_tax,
            price_incl_tax=book.price_incl_tax,
            availability=book.availability,
            stock_count=book.stock_count,
            num_reviews=book.num_reviews,
            rating=book.rating,
            image_url=str(book.image_url),
            source_url=str(book.source_url),
            crawl_timestamp=book.crawl_timestamp,
            status=book.status,
            created_at=book.created_at,
            updated_at=book.updated_at,
        )
        for book in books
    ]

    total_pages = math.ceil(total / page_size) if total > 0 else 0

    logger.info(
        "books_listed",
        page=page,
        page_size=page_size,
        total=total,
        filters={
            "category": category,
            "min_price": min_price,
            "max_price": max_price,
            "rating": rating,
        },
    )

    return BookListResponse(
        books=book_responses,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/{book_id}", response_model=BookDetailResponse)
async def get_book(
    book_id: str,
    include_html: bool = Query(False, description="Include raw HTML"),
    api_key: str = Depends(verify_api_key),
):
    """
    Get specific book by ID.

    - **book_id**: Unique book identifier
    - **include_html**: Include raw HTML in response
    """
    book = BookRepository.find_by_id(book_id)

    if not book:
        raise BookNotFoundError(book_id)

    logger.info("book_retrieved", book_id=book_id)

    return BookDetailResponse(
        book_id=book.book_id,
        name=book.name,
        description=book.description,
        category=book.category,
        price_excl_tax=book.price_excl_tax,
        price_incl_tax=book.price_incl_tax,
        availability=book.availability,
        stock_count=book.stock_count,
        num_reviews=book.num_reviews,
        rating=book.rating,
        image_url=str(book.image_url),
        source_url=str(book.source_url),
        crawl_timestamp=book.crawl_timestamp,
        status=book.status,
        created_at=book.created_at,
        updated_at=book.updated_at,
        content_hash=book.content_hash,
        raw_html=book.raw_html if include_html else None,
    )


@router.get("/categories/list", response_model=list[str])
async def list_categories(api_key: str = Depends(verify_api_key)):
    """
    Get all unique book categories.

    Returns list of category names.
    """
    categories = BookRepository.get_all_categories()

    logger.info("categories_listed", count=len(categories))

    return categories
