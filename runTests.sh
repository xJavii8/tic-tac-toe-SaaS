#!/bin/bash

echo "Setting up clean test environment..."

# Get DB credentials from environment (with defaults)
DB_USER=${POSTGRES_USER:-user}
DB_PASSWORD=${POSTGRES_PASSWORD:-password}
DB_HOST=${POSTGRES_HOSTNAME:-postgres}
DB_PORT=${POSTGRES_INTERNAL_PORT:-5432}

echo "Using DB credentials: $DB_USER@$DB_HOST:$DB_PORT"

echo "Waiting for PostgreSQL..."
until PGPASSWORD=$DB_PASSWORD psql -h $DB_HOST -U $DB_USER -d postgres -c '\q' 2>/dev/null; do
  echo "   Still waiting for PostgreSQL connection..."
  sleep 2
done

# Create test DB
echo "Setting up test DB..."
PGPASSWORD=$DB_PASSWORD psql -h $DB_HOST -U $DB_USER -d postgres -c "CREATE DATABASE ttt_test_db;" 2>/dev/null || true

# Clean existing data and recreate schema
echo "Cleaning test data and schema..."
PGPASSWORD=$DB_PASSWORD psql -h $DB_HOST -U $DB_USER -d ttt_test_db -c "DROP TABLE IF EXISTS matches CASCADE;" 2>/dev/null || echo "   Table doesn't exist yet - will be created by application"

# Initialize DB tables for testing
echo "Initializing DB tables..."
python3 -c "
import sys
sys.path.append('/app')
from src.core.db import init_db
init_db()
print('DB tables created successfully')
" || echo "   Tables will be created during test execution"

echo "Test environment ready, runing tests..."

# Run tests
exec pytest tests/ --cov=src --cov-report=term -v
