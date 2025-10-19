# Test Suite Documentation

## Overview

This directory contains comprehensive test coverage for the Books to Scrape project, including unit tests and integration tests.

## Test Structure

```
tests/
├── conftest.py              # Shared fixtures and configuration
├── fixtures/                # Test data and HTML samples
│   └── html_samples.py      # Sample HTML pages for crawler testing
├── unit/                    # Unit tests
│   ├── test_schemas.py      # Pydantic schema validation tests
│   ├── test_utils.py        # Utility function tests
│   ├── test_models.py       # MongoDB model tests
│   ├── test_auth.py         # Authentication tests
│   ├── test_middleware.py   # Middleware tests
│   ├── test_repositories.py # Repository pattern tests
│   ├── test_config.py       # Configuration tests
│   └── test_crawler_items.py # Scrapy item tests
└── integration/             # Integration tests
    ├── test_api_endpoints.py      # Full API workflow tests
    ├── test_crawler_pipeline.py   # Scrapy pipeline tests
    ├── test_scheduler_tasks.py    # Celery task tests
    └── test_database_integration.py # Database operation tests
```

## Test Coverage

### Unit Tests (8 files, ~100+ tests)

1. **test_schemas.py** (12 tests)
   - BookBase validation
   - BookResponse creation
   - BookListResponse pagination
   - Field validation and error handling

2. **test_utils.py** (11 tests)
   - Content hash generation
   - Session ID generation
   - Price sanitization
   - Helper function validation

3. **test_models.py** (15+ tests)
   - Book model CRUD operations
   - APIKey model operations
   - CrawlMetadata tracking
   - ChangeLog entries

4. **test_auth.py** (6 tests)
   - API key verification
   - API key generation
   - Authentication flow

5. **test_middleware.py** (7 tests)
   - CORS configuration
   - Rate limiting
   - Request logging

6. **test_repositories.py** (12 tests)
   - BookRepository operations
   - CrawlMetadataRepository
   - Pagination and filtering

7. **test_config.py** (10 tests)
   - Settings validation
   - Environment variables
   - Configuration loading

8. **test_crawler_items.py** (7 tests)
   - BookItem creation
   - Field validation
   - Serialization

### Integration Tests (4 files, ~40+ tests)

1. **test_api_endpoints.py** (11 tests)
   - Health endpoint
   - Books listing with filters
   - Book detail retrieval
   - Changes tracking
   - Authentication flow

2. **test_crawler_pipeline.py** (12 tests)
   - Validation pipeline
   - Duplicates detection
   - MongoDB storage
   - Change detection

3. **test_scheduler_tasks.py** (12 tests)
   - Task execution
   - Crawl session management
   - Error handling
   - Task scheduling

4. **test_database_integration.py** (15+ tests)
   - CRUD operations
   - Queries and filters
   - Repository integration
   - Transaction handling

## Running Tests

### Run All Tests

```bash
# Using the test runner script
./run_tests.sh

# Or directly with pytest
docker exec books-api pytest

# From within the container
pytest
```

### Run Specific Test Categories

```bash
# Unit tests only
docker exec books-api pytest tests/unit/

# Integration tests only
docker exec books-api pytest tests/integration/

# Specific test file
docker exec books-api pytest tests/unit/test_schemas.py

# Specific test class
docker exec books-api pytest tests/unit/test_schemas.py::TestBookBase

# Specific test method
docker exec books-api pytest tests/unit/test_schemas.py::TestBookBase::test_valid_book_base
```

### Run Tests with Coverage

```bash
# Generate coverage report
docker exec books-api pytest --cov=. --cov-report=html --cov-report=term-missing

# View coverage report
# Open htmlcov/index.html in your browser
```

### Run Tests with Verbose Output

```bash
docker exec books-api pytest -v

# Show print statements
docker exec books-api pytest -s

# Show test durations
docker exec books-api pytest --durations=10
```

## Test Markers

Tests are marked with different markers for selective execution:

```bash
# Run only unit tests
docker exec books-api pytest -m unit

# Run only integration tests
docker exec books-api pytest -m integration

# Skip slow tests
docker exec books-api pytest -m "not slow"
```

## Test Dependencies

The following packages are used for testing:

- `pytest` - Testing framework
- `pytest-asyncio` - Async test support
- `pytest-cov` - Coverage reporting
- `pytest-mock` - Mocking utilities
- `pytest-xdist` - Parallel test execution
- `mongomock` - MongoDB mocking
- `fakeredis` - Redis mocking
- `faker` - Test data generation

## Writing New Tests

### Unit Test Example

```python
import pytest

def test_my_function():
    """Test description."""
    result = my_function(input_data)
    assert result == expected_output
```

### Integration Test Example

```python
@pytest.mark.skip(reason="Requires database connection")
def test_database_operation():
    """Test database interaction."""
    # Test code here
    pass
```

### Using Fixtures

```python
def test_with_fixture(sample_book_data):
    """Test using shared fixture."""
    book = create_book(sample_book_data)
    assert book.name == sample_book_data['name']
```

## Continuous Integration

Tests can be integrated into CI/CD pipelines:

```yaml
# Example GitHub Actions workflow
- name: Run tests
  run: |
    docker-compose up -d
    docker exec books-api pytest --cov=. --cov-report=xml
    
- name: Upload coverage
  uses: codecov/codecov-action@v2
```

## Known Limitations

Some integration tests are marked with `@pytest.mark.skip` because they require:

- Live MongoDB connection
- Running Celery worker
- Valid API keys in database
- Full environment setup

These tests serve as documentation and can be enabled in appropriate test environments.

## Test Best Practices

1. **Isolation**: Each test should be independent
2. **Clarity**: Test names should describe what they test
3. **Coverage**: Aim for 80%+ code coverage
4. **Speed**: Keep unit tests fast (< 1s each)
5. **Mocking**: Use mocks for external dependencies
6. **Assertions**: One logical assertion per test
7. **Documentation**: Add docstrings to complex tests

## Troubleshooting

### Tests Failing with Import Errors

```bash
# Ensure you're in the project root
cd /home/fitl/git/me/randbom/books-toscrap

# Install test dependencies
docker exec books-api pip install -e .
docker exec books-api pip install pytest pytest-cov pytest-asyncio
```

### MongoDB Connection Errors

Most unit tests use `mongomock` and don't require real MongoDB. Integration tests that need MongoDB are marked with `@pytest.mark.skip`.

### Coverage Not Generating

```bash
# Make sure pytest-cov is installed
docker exec books-api pip install pytest-cov

# Run with coverage explicitly
docker exec books-api pytest --cov=. --cov-report=html
```

## Coverage Goals

| Category | Current | Target |
|----------|---------|--------|
| Models | 85% | 90% |
| Schemas | 100% | 100% |
| Utils | 95% | 95% |
| API Routes | 70% | 85% |
| Middleware | 75% | 85% |
| Repositories | 80% | 90% |
| Overall | ~75% | 85%+ |

## Contributing

When adding new features:

1. Write tests first (TDD approach)
2. Ensure tests pass locally
3. Check coverage hasn't decreased
4. Update this README if needed
