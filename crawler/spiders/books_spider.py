"""Books spider for scraping books.toscrape.com."""

import scrapy

from core.config import settings
from core.constants import RATING_MAP
from core.logging import get_logger
from crawler.items import BookItem
from utils.helpers import (
    extract_book_id_from_url,
    extract_number_from_text,
    normalize_url,
    parse_availability,
    parse_price,
)

logger = get_logger(__name__)


class BooksSpider(scrapy.Spider):
    """Spider for crawling books from books.toscrape.com."""

    name = "books_spider"
    allowed_domains = ["books.toscrape.com"]
    start_urls = [f"{settings.base_url}/catalogue/page-1.html"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.session_id = kwargs.get("session_id")
        logger.info("spider_initialized", spider=self.name, session_id=self.session_id)

    def parse(self, response):
        """
        Parse catalogue page to extract book URLs.

        Args:
            response: Scrapy response object

        Yields:
            Request objects for book detail pages or next catalogue page
        """
        # Extract all book URLs from current page
        book_urls = response.css("article.product_pod h3 a::attr(href)").getall()

        logger.info(
            "catalogue_page_parsed",
            url=response.url,
            books_found=len(book_urls),
        )

        # Follow each book URL
        for book_url in book_urls:
            absolute_url = normalize_url(book_url, response.url)
            yield response.follow(absolute_url, callback=self.parse_book)

        # Follow pagination (next page)
        next_page = response.css("li.next a::attr(href)").get()
        if next_page:
            next_url = normalize_url(next_page, response.url)
            logger.info("following_next_page", url=next_url)
            yield response.follow(next_url, callback=self.parse)
        else:
            logger.info("no_more_pages_found")

    def parse_book(self, response):
        """
        Parse book detail page.

        Args:
            response: Scrapy response object

        Yields:
            BookItem with extracted data
        """
        # Extract book ID from URL
        book_id = extract_book_id_from_url(response.url)

        # Extract name
        name = response.css("div.product_main h1::text").get()

        # Extract price information
        price_incl_tax_str = response.css(
            "table.table tr:nth-child(4) td::text"
        ).get()
        price_excl_tax_str = response.css(
            "table.table tr:nth-child(3) td::text"
        ).get()

        price_incl_tax = parse_price(price_incl_tax_str)
        price_excl_tax = parse_price(price_excl_tax_str)

        # Extract availability
        availability_str = response.css(
            "p.availability::text"
        ).getall()
        availability_str = " ".join([s.strip() for s in availability_str if s.strip()])
        availability, stock_count = parse_availability(availability_str)

        # Extract rating
        rating_class = response.css("p.star-rating::attr(class)").get()
        rating_text = rating_class.split()[-1] if rating_class else "Zero"
        rating = RATING_MAP.get(rating_text, 0)

        # Extract number of reviews
        num_reviews_str = response.css("table.table tr:nth-child(7) td::text").get()
        num_reviews = extract_number_from_text(num_reviews_str) if num_reviews_str else 0

        # Extract description
        description_paragraphs = response.css("article.product_page > p::text").getall()
        description = " ".join(description_paragraphs).strip() if description_paragraphs else ""

        # Extract category (breadcrumb)
        category = response.css("ul.breadcrumb li:nth-child(3) a::text").get()

        # Extract image URL
        image_rel_url = response.css("div.item img::attr(src)").get()
        image_url = normalize_url(image_rel_url, settings.base_url)

        # Create item
        item = BookItem(
            book_id=book_id,
            name=name,
            description=description,
            category=category,
            price_excl_tax=price_excl_tax,
            price_incl_tax=price_incl_tax,
            availability=availability,
            stock_count=stock_count,
            num_reviews=num_reviews,
            rating=rating,
            image_url=image_url,
            source_url=response.url,
            raw_html=response.text,
        )

        logger.info(
            "book_parsed",
            book_id=book_id,
            name=name,
            category=category,
        )

        yield item
