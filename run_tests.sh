#!/bin/bash
# Script to run tests locally
# Usage: ./run_tests.sh

set -e

echo "Setting up test environment..."

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source .venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Set test environment variables (disable Redis for tests)
export REDIS_ENABLED=false
export CACHE_ENABLED=false
export POSTGRES_HOST=localhost
export POSTGRES_PORT=5432
export POSTGRES_USER=test
export POSTGRES_PASSWORD=test
export POSTGRES_DB=test_db
export SECRET_KEY=test-secret-key-for-tests
export MASTER_KEY=test-master-key-for-tests

echo ""
echo "Running tests..."
echo "================================================"

# Run tests
pytest -v --tb=short

echo ""
echo "================================================"
echo "Tests completed!"

