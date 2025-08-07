#!/bin/bash
set -e

# Default values
PORT=${TTT_INTERNAL_PORT:-8000}
WORKERS=${TTT_WORKERS:-4}

if [ "$TTT_ENV" = "dev" ]; then
    exec uvicorn src.main:app --host 0.0.0.0 --port "$PORT" --reload
else
    exec uvicorn src.main:app --host 0.0.0.0 --port "$PORT" --workers "$WORKERS"
fi
