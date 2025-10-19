# Books to Scrape - Web Crawling Project

A production-grade web crawling system for monitoring and serving book data from books.toscrape.com with FastAPI, Scrapy, MongoDB, Celery, and intelligent change detection.

## 🚀 Tech Stack

- **Web Framework**: FastAPI (async REST API with auto-generated OpenAPI docs)
- **Crawler**: Scrapy (production-grade web scraping framework)
- **Database**: MongoDB 6.0+ (NoSQL document storage)
- **ODM**: MongoEngine (MongoDB object-document mapper)
- **Async DB Driver**: Motor (async MongoDB driver for FastAPI)
- **Task Queue**: Celery (distributed task processing)
- **Scheduler**: Celery Beat (periodic task scheduling)
- **Message Broker**: Redis 7.0+ (Celery broker and caching)
- **Package Manager**: Poetry (dependency management)
- **Containerization**: Docker + Docker Compose

## 📁 Project Structure

```
books-toscrap/
├── api/                      # FastAPI application
│   ├── routes/              # API route handlers
│   │   ├── books.py         # Book endpoints
│   │   ├── changes.py       # Change log endpoints
│   │   └── health.py        # Health check
│   ├── schemas/             # Pydantic request/response models
│   │   ├── book.py          # Book schemas
│   │   ├── change.py        # Change log schemas
│   │   └── common.py        # Common schemas (pagination, filters)
│   ├── main.py              # FastAPI app initialization
│   ├── dependencies.py      # FastAPI dependencies (auth, db)
│   ├── auth.py              # API key authentication
│   ├── middleware.py        # Rate limiting, CORS, logging
│   └── exceptions.py        # Custom exceptions
│
├── crawler/                 # Scrapy project
│   ├── spiders/            # Spider implementations
│   │   ├── books_spider.py # Main book crawler
│   │   └── base_spider.py  # Base spider class
│   ├── pipelines/          # Data processing pipelines
│   ├── settings.py         # Scrapy settings
│   ├── middlewares.py      # Custom Scrapy middlewares
│   ├── items.py            # Scrapy Items
│   └── itemloaders.py      # ItemLoaders for data extraction
│
├── models/                  # MongoEngine database models
│   ├── book.py             # Book document model
│   ├── change_log.py       # ChangeLog document model
│   ├── crawl_metadata.py   # CrawlMetadata document model
│   └── api_key.py          # APIKey document model
│
├── scheduler/               # Celery tasks and configuration
│   ├── celery_app.py       # Celery application setup
│   ├── tasks.py            # Celery tasks (crawler, notifications)
│   ├── detector.py         # Change detection logic
│   ├── notifier.py         # Email/alert notifications
│   └── reporter.py         # Report generation (CSV/JSON)
│
├── database/                # Database layer
│   ├── connection.py       # MongoDB connection (MongoEngine & Motor)
│   ├── repositories.py     # Data access layer / query helpers
│   └── indexes.py          # Index creation scripts
│
├── core/                    # Core configuration
│   ├── config.py           # Pydantic Settings configuration
│   ├── logging.py          # Logging setup (structlog)
│   └── constants.py        # Application constants
│
├── utils/                   # Utility functions
│   ├── hashing.py          # Content hashing utilities
│   ├── helpers.py          # Common helper functions
│   ├── retry.py            # Retry decorators (tenacity)
│   └── validators.py       # Custom validators
│
├── tests/                   # Tests
│   ├── unit/               # Unit tests
│   ├── integration/        # Integration tests
│   └── fixtures/           # Test fixtures and mock data
│
├── scripts/                 # Utility scripts
│   ├── run_crawler.py      # Manual crawl trigger
│   ├── init_db.py          # Create indexes, setup DB
│   ├── generate_api_key.py # Generate API keys
│   └── export_data.py      # Data export utilities
│
├── docker/                  # Docker configuration
│   ├── Dockerfile.api      # FastAPI container
│   ├── Dockerfile.celery   # Celery container
│   └── mongo-init.js       # MongoDB initialization script
│
├── docs/                    # Documentation
│   └── api/                # API documentation
│
├── logs/                    # Application logs (gitignored)
├── data/                    # Data exports (gitignored)
│
├── pyproject.toml          # Poetry configuration
├── poetry.lock             # Poetry lock file
├── docker-compose.yml      # Multi-container orchestration
├── .env.example            # Example environment variables
├── .env                    # Actual environment (gitignored)
├── .gitignore              # Git ignore rules
└── README.md               # This file
```

## 🛠️ Setup Instructions

### Prerequisites

- Python 3.11+
- Poetry (for local development)
- Docker & Docker Compose (recommended)

### Option 1: Docker Setup (Recommended)

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd books-toscrap
   ```

2. **Copy environment file**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration if needed
   ```

3. **Start all services**
   ```bash
   docker-compose up --build
   ```

   This will start:
   - MongoDB (port 27017)
   - Redis (port 6379)
   - FastAPI (port 8000)
   - Celery Worker
   - Celery Beat (scheduler)
   - Flower (Celery monitoring, port 5555)

4. **Access the services**
   - API Documentation: http://localhost:8000/docs
   - Flower Dashboard: http://localhost:5555
   - Health Check: http://localhost:8000/health

### Option 2: Local Development Setup

1. **Install Poetry** (if not already installed)
   ```bash
   curl -sSL https://install.python-poetry.org | python3 -
   ```

2. **Clone and setup**
   ```bash
   git clone <repository-url>
   cd books-toscrap
   ```

3. **Install dependencies**
   ```bash
   poetry install
   ```

4. **Activate virtual environment**
   ```bash
   poetry shell
   ```

5. **Start MongoDB and Redis** (using Docker)
   ```bash
   docker run -d -p 27017:27017 --name books-mongo \
     -e MONGO_INITDB_ROOT_USERNAME=admin \
     -e MONGO_INITDB_ROOT_PASSWORD=admin123 \
     mongo:6.0

   docker run -d -p 6379:6379 --name books-redis redis:7-alpine
   ```

6. **Copy environment file**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

7. **Initialize database**
   ```bash
   python scripts/init_db.py
   ```

8. **Start services** (in separate terminals)
   
   Terminal 1 - API:
   ```bash
   uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
   ```

   Terminal 2 - Celery Worker:
   ```bash
   celery -A scheduler.celery_app worker --loglevel=info
   ```

   Terminal 3 - Celery Beat:
   ```bash
   celery -A scheduler.celery_app beat --loglevel=info
   ```

   Terminal 4 - Flower (optional):
   ```bash
   celery -A scheduler.celery_app flower --port=5555
   ```

## 🔧 Development Commands

### Poetry Commands

```bash
# Install dependencies
poetry install

# Add a new dependency
poetry add <package-name>

# Add a development dependency
poetry add --group dev <package-name>

# Update dependencies
poetry update

# Show installed packages
poetry show

# Run a command in the virtual environment
poetry run python script.py
```

### Code Quality

```bash
# Format code
poetry run black .
poetry run isort .

# Lint code
poetry run ruff check .

# Type checking
poetry run mypy .

# Run all pre-commit hooks
poetry run pre-commit run --all-files
```

### Testing

```bash
# Run all tests
poetry run pytest

# Run with coverage
poetry run pytest --cov=. --cov-report=html

# Run specific test file
poetry run pytest tests/unit/test_spiders.py -v

# Run with parallel execution
poetry run pytest -n auto

# Run only unit tests
poetry run pytest tests/unit/ -v

# Run only integration tests
poetry run pytest tests/integration/ -v
```

### Scrapy Commands

```bash
# List available spiders
poetry run scrapy list

# Run spider
poetry run scrapy crawl books_spider

# Run spider with custom settings
poetry run scrapy crawl books_spider -s CONCURRENT_REQUESTS=8

# Test spider with specific URL
poetry run scrapy parse https://books.toscrape.com/catalogue/page-1.html --spider=books_spider
```

### Database Operations

```bash
# Connect to MongoDB (Docker)
docker-compose exec mongodb mongosh -u admin -p admin123

# Initialize database
poetry run python scripts/init_db.py

# Generate API key
poetry run python scripts/generate_api_key.py

# Export data
poetry run python scripts/export_data.py
```

### Docker Commands

```bash
# Build and start all services
docker-compose up --build

# Start in detached mode
docker-compose up -d

# View logs
docker-compose logs -f api
docker-compose logs -f celery_worker
docker-compose logs -f celery_beat

# Stop all services
docker-compose down

# Clean up (including volumes)
docker-compose down -v

# Restart a specific service
docker-compose restart api
```

## 📊 API Endpoints

### Books

- `GET /books` - List all books with filtering and pagination
  - Query params: `category`, `min_price`, `max_price`, `rating`, `sort_by`, `page`, `page_size`
  
- `GET /books/{book_id}` - Get specific book details

### Changes

- `GET /changes` - Get recent change logs
  - Query params: `since`, `book_id`, `change_type`, `limit`, `page`

### Health

- `GET /health` - Health check endpoint

### Authentication

All endpoints require an API key in the header:
```
X-API-Key: your_api_key_here
```

### Example Requests

```bash
# Get all books with pagination
curl "http://localhost:8000/books?page=1&page_size=20" \
  -H "X-API-Key: test_key_1"

# Filter by category and rating
curl "http://localhost:8000/books?category=Fiction&rating=4" \
  -H "X-API-Key: test_key_1"

# Get specific book
curl "http://localhost:8000/books/book_id_123" \
  -H "X-API-Key: test_key_1"

# Get recent changes
curl "http://localhost:8000/changes?limit=50" \
  -H "X-API-Key: test_key_1"
```

## 🔐 Environment Variables

Key environment variables (see `.env.example` for complete list):

```bash
# MongoDB
MONGODB_URI=mongodb://localhost:27017
MONGODB_DATABASE=books_toscrape

# Redis & Celery
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/1
CELERY_RESULT_BACKEND=redis://localhost:6379/2

# API
API_KEYS=test_key_1,test_key_2,test_key_3
RATE_LIMIT=100

# Crawler
BASE_URL=https://books.toscrape.com
CRAWLER_CONCURRENCY=16
CRAWLER_DOWNLOAD_DELAY=0.5

# Scheduler
SCHEDULE_HOUR=2
SCHEDULE_MINUTE=0
TIMEZONE=UTC

# Logging
LOG_LEVEL=INFO
```

## 🎯 Features

- ✅ **Production-grade web crawling** with Scrapy
- ✅ **Async REST API** with FastAPI and automatic OpenAPI docs
- ✅ **Distributed task processing** with Celery and Redis
- ✅ **Automatic change detection** with content hashing
- ✅ **Scheduled daily crawls** with Celery Beat
- ✅ **API key authentication** and rate limiting
- ✅ **MongoDB storage** with MongoEngine ODM
- ✅ **Comprehensive logging** with structlog
- ✅ **Docker containerization** for easy deployment
- ✅ **Poetry package management** for clean dependency handling
- ✅ **Type hints and validation** with Pydantic
- ✅ **Code quality tools** (Black, Ruff, MyPy)
- ✅ **Test coverage** with pytest
- ✅ **Celery monitoring** with Flower

## 📈 Architecture

```
┌─────────────┐
│   Client    │
└──────┬──────┘
       │ HTTP/REST
       ▼
┌─────────────────────────────────┐
│      FastAPI Application        │
│  (API Key Auth, Rate Limiting)  │
└──────┬─────────────────┬────────┘
       │                 │
       ▼                 ▼
┌────────────┐    ┌────────────┐
│  MongoDB   │    │   Redis    │
│  (Motor)   │    │  (Cache)   │
└────────────┘    └─────┬──────┘
       ▲                │
       │                │ Broker
       │         ┌──────▼──────┐
       │         │   Celery    │
       │         │   Worker    │
       │         └──────┬──────┘
       │                │
       │         ┌──────▼──────┐
       │         │   Celery    │
       │         │    Beat     │
       │         └──────┬──────┘
       │                │
       │         ┌──────▼──────┐
       │         │   Scrapy    │
       └─────────│   Crawler   │
                 └─────────────┘
                       │
                       ▼
              books.toscrape.com
```