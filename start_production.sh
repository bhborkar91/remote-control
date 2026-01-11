#!/bin/bash

# Production startup script for remote-control backend
# This script starts the backend with Gunicorn WSGI server

# Set default values
export MODE=production
export HOST=${HOST:-0.0.0.0}
export PORT=${PORT:-5000}
export WORKERS=${WORKERS:-4}
export LOG_LEVEL=${LOG_LEVEL:-info}

# Ensure we're in the backend directory
cd "$(dirname "$0")/backend" || exit 1

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Creating one..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install/update dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Start the application with Gunicorn
echo "Starting production server on $HOST:$PORT with $WORKERS workers..."
gunicorn \
    --config gunicorn_config.py \
    --bind "$HOST:$PORT" \
    --workers "$WORKERS" \
    --worker-class geventwebsocket.gunicorn.workers.GeventWebSocketWorker \
    --log-level "$LOG_LEVEL" \
    --access-logfile - \
    --error-logfile - \
    app:app
