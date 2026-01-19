# Script to run tests locally
# Usage: .\run_tests.ps1

Write-Host "Setting up test environment..." -ForegroundColor Cyan

# Check if virtual environment exists
if (-not (Test-Path ".venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv .venv
}

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Cyan
& .\.venv\Scripts\Activate.ps1

# Upgrade pip
Write-Host "Upgrading pip..." -ForegroundColor Cyan
python -m pip install --upgrade pip

# Install dependencies
Write-Host "Installing dependencies..." -ForegroundColor Cyan
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Set test environment variables (disable Redis for tests)
$env:REDIS_ENABLED = "false"
$env:CACHE_ENABLED = "false"
$env:POSTGRES_HOST = "localhost"
$env:POSTGRES_PORT = "5432"
$env:POSTGRES_USER = "test"
$env:POSTGRES_PASSWORD = "test"
$env:POSTGRES_DB = "test_db"
$env:SECRET_KEY = "test-secret-key-for-tests"
$env:MASTER_KEY = "test-master-key-for-tests"

Write-Host "`nRunning tests..." -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Green

# Run tests
pytest -v --tb=short

Write-Host "`n================================================" -ForegroundColor Green
Write-Host "Tests completed!" -ForegroundColor Green

