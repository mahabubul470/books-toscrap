#!/bin/bash

# Test runner script for Books to Scrape project

set -e

echo "=================================="
echo "  Books to Scrape - Test Suite"
echo "=================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if running in Docker
if [ -f /.dockerenv ]; then
    echo "Running in Docker container"
    DOCKER_EXEC=""
else
    echo "Running on host machine"
    DOCKER_EXEC="docker exec books-api"
fi

# Function to run tests
run_tests() {
    echo -e "${YELLOW}Running $1...${NC}"
    if $DOCKER_EXEC pytest $2 -v; then
        echo -e "${GREEN}✓ $1 passed${NC}"
        return 0
    else
        echo -e "${RED}✗ $1 failed${NC}"
        return 1
    fi
}

# Install test dependencies if needed
echo -e "${YELLOW}Ensuring test dependencies are installed...${NC}"
$DOCKER_EXEC pip install -q pytest pytest-cov pytest-asyncio pytest-mock mongomock fakeredis faker 2>/dev/null || true

echo ""
echo "=================================="
echo "  Running Unit Tests"
echo "=================================="
echo ""

# Run unit tests
run_tests "Schema Tests" "tests/unit/test_schemas.py"
run_tests "Utils Tests" "tests/unit/test_utils.py"
run_tests "Models Tests" "tests/unit/test_models.py"
run_tests "Auth Tests" "tests/unit/test_auth.py"
run_tests "Middleware Tests" "tests/unit/test_middleware.py"
run_tests "Repository Tests" "tests/unit/test_repositories.py"
run_tests "Config Tests" "tests/unit/test_config.py"
run_tests "Crawler Items Tests" "tests/unit/test_crawler_items.py"

echo ""
echo "=================================="
echo "  Running Integration Tests"
echo "=================================="
echo ""

# Run integration tests (many will be skipped)
run_tests "API Endpoints Tests" "tests/integration/test_api_endpoints.py"
run_tests "Crawler Pipeline Tests" "tests/integration/test_crawler_pipeline.py"
run_tests "Scheduler Tasks Tests" "tests/integration/test_scheduler_tasks.py"
run_tests "Database Integration Tests" "tests/integration/test_database_integration.py"

echo ""
echo "=================================="
echo "  Running Coverage Report"
echo "=================================="
echo ""

# Run all tests with coverage
echo -e "${YELLOW}Generating coverage report...${NC}"
$DOCKER_EXEC pytest --cov=. --cov-report=term-missing --cov-report=html tests/

echo ""
echo "=================================="
echo "  Test Summary"
echo "=================================="
echo ""

# Count test files
UNIT_TESTS=$(find tests/unit -name "test_*.py" | wc -l)
INTEGRATION_TESTS=$(find tests/integration -name "test_*.py" | wc -l)
TOTAL_TESTS=$((UNIT_TESTS + INTEGRATION_TESTS))

echo "Unit test files: $UNIT_TESTS"
echo "Integration test files: $INTEGRATION_TESTS"
echo "Total test files: $TOTAL_TESTS"
echo ""
echo -e "${GREEN}Coverage report generated in htmlcov/index.html${NC}"
echo ""

exit 0
