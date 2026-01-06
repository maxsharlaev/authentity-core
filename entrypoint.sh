#!/bin/sh
set -e

echo "Starting SSO application..."

# Wait for PostgreSQL to be ready
echo "Waiting for PostgreSQL to be ready..."
until pg_isready -h "$POSTGRES_HOST" -p "$POSTGRES_PORT" -U "$POSTGRES_USER" > /dev/null 2>&1; do
  echo "PostgreSQL is unavailable - sleeping"
  sleep 2
done

echo "PostgreSQL is ready!"

# Wait for Redis to be ready (optional - only if REDIS_ENABLED is true)
# Check if Redis is enabled (default: true if REDIS_HOST is set)
if [ -n "$REDIS_HOST" ] && [ "${REDIS_ENABLED:-true}" != "false" ]; then
  echo "Waiting for Redis to be ready..."
  MAX_RETRIES=10
  RETRY_COUNT=0
  
  until redis-cli -h "$REDIS_HOST" -p "${REDIS_PORT:-6379}" ping > /dev/null 2>&1; do
    RETRY_COUNT=$((RETRY_COUNT + 1))
    if [ $RETRY_COUNT -ge $MAX_RETRIES ]; then
      echo "Warning: Redis is not available after $MAX_RETRIES attempts"
      echo "Application will continue without Redis caching"
      break
    fi
    echo "Redis is unavailable - sleeping (attempt $RETRY_COUNT/$MAX_RETRIES)"
    sleep 2
  done
  
  if [ $RETRY_COUNT -lt $MAX_RETRIES ]; then
    echo "Redis is ready!"
  fi
elif [ "${REDIS_ENABLED:-true}" = "false" ]; then
  echo "Redis is disabled via REDIS_ENABLED=false"
fi

# Run database migrations
echo "Running database migrations..."
cd /app/database

# Check if migrations directory exists and has migration files
MIGRATIONS_DIR="alembic/versions"
if [ -d "$MIGRATIONS_DIR" ]; then
  # Count migration files (excluding __init__.py and __pycache__)
  MIGRATION_COUNT=$(find "$MIGRATIONS_DIR" -name "*.py" ! -name "__init__.py" ! -path "*/__pycache__/*" 2>/dev/null | wc -l)
  
  if [ "$MIGRATION_COUNT" -gt 0 ]; then
    echo "Found $MIGRATION_COUNT migration file(s), running Alembic migrations..."
    # Alembic will use database URL from config.py (via environment variables)
    alembic upgrade head
    echo "Migrations completed successfully!"
  else
    echo "No migration files found in $MIGRATIONS_DIR. Skipping migrations."
    echo "Note: Tables will be created automatically on first run if using SQLAlchemy metadata."
  fi
else
  echo "Migrations directory $MIGRATIONS_DIR not found. Skipping migrations."
fi

# Return to app directory
cd /app

# Start the application
echo "Starting application..."
exec uvicorn main:app --host 0.0.0.0 --port 8000

