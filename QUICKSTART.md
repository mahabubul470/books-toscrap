# Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Option 1: Docker (Fastest)

```bash
# 1. Start all services
docker-compose up --build

# 2. Wait for services to be ready (~30 seconds)
# Watch for "application_startup" in logs

# 3. Access the API
open http://localhost:8000/docs

# 4. Monitor Celery tasks
open http://localhost:5555
```

**That's it!** The system is running:
- ✅ API at http://localhost:8000
- ✅ MongoDB at localhost:27017
- ✅ Redis at localhost:6379
- ✅ Celery Worker processing tasks
- ✅ Celery Beat scheduling daily crawls
- ✅ Flower monitoring at http://localhost:5555

### Option 2: Local Development

```bash
# 1. Install dependencies
poetry install

# 2. Start databases
docker-compose up mongodb redis -d

# 3. Initialize database
poetry run python scripts/init_db.py

# 4. Start API (Terminal 1)
poetry run uvicorn api.main:app --reload

# 5. Start Celery Worker (Terminal 2)
poetry run celery -A scheduler.celery_app worker --loglevel=info

# 6. Start Celery Beat (Terminal 3)
poetry run celery -A scheduler.celery_app beat --loglevel=info
```

## 📚 First API Calls

### 1. Health Check
```bash
curl http://localhost:8000/health
```

Response:
```json
{
  "status": "healthy",
  "version": "0.1.0",
  "timestamp": "2025-10-15T04:53:59.123Z"
}
```

### 2. Trigger Manual Crawl
```bash
# Run crawler manually
docker-compose exec celery_worker python scripts/run_crawler.py

# OR locally
poetry run python scripts/run_crawler.py
```

This will:
- Crawl all books from books.toscrape.com
- Store data in MongoDB
- Log changes
- Take ~2-3 minutes for 1000 books

### 3. Check Crawled Books
```bash
curl -H "X-API-Key: test_key_1" \
  "http://localhost:8000/books?page=1&page_size=10"
```

### 4. Filter Books
```bash
# Get Fiction books with 5-star rating
curl -H "X-API-Key: test_key_1" \
  "http://localhost:8000/books?category=Fiction&rating=5"

# Get books under $20
curl -H "X-API-Key: test_key_1" \
  "http://localhost:8000/books?max_price=20"
```

### 5. View Recent Changes
```bash
curl -H "X-API-Key: test_key_1" \
  "http://localhost:8000/changes?limit=20"
```

## 🔧 Common Tasks

### Generate New API Key
```bash
# Docker
docker-compose exec api python scripts/generate_api_key.py "My App" 500 30

# Local
poetry run python scripts/generate_api_key.py "My App" 500 30
```

Parameters:
- Name: "My App"
- Rate limit: 500 requests/hour
- Expires: 30 days

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f api
docker-compose logs -f celery_worker
docker-compose logs -f celery_beat
```

### Access MongoDB
```bash
# Docker
docker-compose exec mongodb mongosh -u admin -p admin123

# Then run:
use books_toscrape
db.books.countDocuments()
db.books.find().limit(5)
```

### Access Redis
```bash
docker-compose exec redis redis-cli

# Check keys
KEYS *

# Monitor commands
MONITOR
```

### Restart Services
```bash
# Restart specific service
docker-compose restart api
docker-compose restart celery_worker

# Restart all
docker-compose restart
```

### Stop Everything
```bash
# Stop containers
docker-compose down

# Stop and remove volumes (clean state)
docker-compose down -v
```

## 📊 Monitor Tasks

### Flower Dashboard
Open http://localhost:5555

Features:
- View active/completed tasks
- Task success/failure rates
- Worker status
- Task history
- Real-time monitoring

### Trigger Task Manually
```bash
# In Python shell
from scheduler.tasks import crawl_books_task
result = crawl_books_task.delay()
result.get()  # Wait for result
```

## 🔍 Explore API

### Interactive Documentation
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

Features:
- Try API endpoints directly
- View request/response schemas
- Authentication with API key
- Example values

### Available Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/` | GET | API info |
| `/books` | GET | List books with filters |
| `/books/{book_id}` | GET | Get specific book |
| `/books/categories/list` | GET | List all categories |
| `/changes` | GET | List recent changes |

## 🐛 Troubleshooting

### Problem: Port already in use
```bash
# Change ports in docker-compose.yml
# Or stop conflicting services
docker ps  # Check running containers
```

### Problem: MongoDB connection failed
```bash
# Check MongoDB is running
docker-compose ps mongodb

# Check logs
docker-compose logs mongodb

# Restart MongoDB
docker-compose restart mongodb
```

### Problem: Celery worker not picking up tasks
```bash
# Check worker logs
docker-compose logs celery_worker

# Restart worker
docker-compose restart celery_worker

# Check Redis connection
docker-compose exec redis redis-cli ping
```

### Problem: API returns 401 Unauthorized
```bash
# Make sure you're using a valid API key
# Default keys: test_key_1, test_key_2, test_key_3

# Or generate a new one
docker-compose exec api python scripts/generate_api_key.py "Test" 100
```

## 📈 Performance Tips

### Faster Crawling
Edit `.env`:
```bash
CRAWLER_CONCURRENCY=32  # Increase concurrent requests
CRAWLER_DOWNLOAD_DELAY=0.25  # Reduce delay (be respectful!)
```

### More Workers
Edit `docker-compose.yml`:
```yaml
celery_worker:
  command: celery -A scheduler.celery_app worker --loglevel=info --concurrency=8
```

### Enable Caching
Add Redis caching in API routes for frequently accessed data.

## 🎯 What's Next?

1. **Run your first crawl**: `poetry run python scripts/run_crawler.py`
2. **Explore the API**: Visit http://localhost:8000/docs
3. **Monitor tasks**: Visit http://localhost:5555
4. **View data**: Query MongoDB or use API endpoints
5. **Schedule crawls**: Celery Beat runs daily at 2 AM UTC

## 🎉 You're All Set!
