"""Scrapy items definition."""

import scrapy


class BookItem(scrapy.Item):
    """Book item for Scrapy spider."""

    # Unique identifier
    book_id = scrapy.Field()

    # Book Information
    name = scrapy.Field()
    description = scrapy.Field()
    category = scrapy.Field()

    # Pricing
    price_excl_tax = scrapy.Field()
    price_incl_tax = scrapy.Field()

    # Availability
    availability = scrapy.Field()
    stock_count = scrapy.Field()

    # Ratings & Reviews
    num_reviews = scrapy.Field()
    rating = scrapy.Field()

    # Media
    image_url = scrapy.Field()

    # Metadata
    source_url = scrapy.Field()

    # Raw Data
    raw_html = scrapy.Field()
    content_hash = scrapy.Field()
