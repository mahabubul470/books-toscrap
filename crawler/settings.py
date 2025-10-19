"""Scrapy settings."""

import os

from core.config import settings

# Scrapy settings for crawler project
BOT_NAME = "books_crawler"

SPIDER_MODULES = ["crawler.spiders"]
NEWSPIDER_MODULE = "crawler.spiders"

# Crawl responsibly
ROBOTSTXT_OBEY = settings.robotstxt_obey
USER_AGENT = settings.crawler_user_agent

# Concurrency & Speed
CONCURRENT_REQUESTS = settings.crawler_concurrency
DOWNLOAD_DELAY = settings.crawler_download_delay
CONCURRENT_REQUESTS_PER_DOMAIN = settings.crawler_concurrency

# Auto throttle settings
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = settings.crawler_download_delay
AUTOTHROTTLE_MAX_DELAY = 3.0
AUTOTHROTTLE_TARGET_CONCURRENCY = settings.crawler_concurrency / 2
AUTOTHROTTLE_DEBUG = False

# Retry Settings
RETRY_ENABLED = True
RETRY_TIMES = settings.crawler_max_retries
RETRY_HTTP_CODES = [500, 502, 503, 504, 408, 429]

# Download timeout
DOWNLOAD_TIMEOUT = settings.crawler_timeout

# Pipelines
ITEM_PIPELINES = {
    "crawler.pipelines.ValidationPipeline": 100,
    "crawler.pipelines.DuplicationCheckPipeline": 200,
    "crawler.pipelines.ContentHashPipeline": 300,
    "crawler.pipelines.MongoDBPipeline": 400,
}

# MongoDB Settings
MONGODB_URI = settings.mongodb_uri
MONGODB_DATABASE = settings.mongodb_database

# Logging
LOG_LEVEL = settings.scrapy_log_level
LOG_FORMAT = "%(asctime)s [%(name)s] %(levelname)s: %(message)s"
LOG_DATEFORMAT = "%Y-%m-%d %H:%M:%S"

# Disable cookies
COOKIES_ENABLED = False

# HTTP cache (for development)
if settings.is_development:
    HTTPCACHE_ENABLED = True
    HTTPCACHE_EXPIRATION_SECS = 3600
    HTTPCACHE_DIR = "httpcache"
    HTTPCACHE_IGNORE_HTTP_CODES = [500, 502, 503, 504, 408, 429]
else:
    HTTPCACHE_ENABLED = False

# Request fingerprinter
REQUEST_FINGERPRINTER_IMPLEMENTATION = "2.7"

# Twisted reactor
TWISTED_REACTOR = "twisted.internet.asyncioreactor.AsyncioSelectorReactor"
