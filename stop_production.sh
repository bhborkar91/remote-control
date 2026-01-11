#!/bin/bash

# Stop script for remote-control production deployment

set -e

PROJECT_ROOT="$(cd "$(dirname "$0")" && pwd)"

echo "Stopping Remote Control services..."
echo ""

# Stop Gunicorn
if [ -f "$PROJECT_ROOT/gunicorn.pid" ]; then
    PID=$(cat "$PROJECT_ROOT/gunicorn.pid")
    if ps -p $PID > /dev/null 2>&1; then
        echo "Stopping backend (PID: $PID)..."
        kill $PID 2>/dev/null || sudo kill $PID 2>/dev/null
        rm -f "$PROJECT_ROOT/gunicorn.pid"
        echo "✓ Backend stopped"
    else
        echo "Backend not running (stale PID file)"
        rm -f "$PROJECT_ROOT/gunicorn.pid"
    fi
else
    # Try to kill by name
    if pkill -f "gunicorn.*app:app" 2>/dev/null; then
        echo "✓ Backend stopped"
    else
        echo "Backend not running"
    fi
fi

# Stop Nginx
if pgrep nginx > /dev/null; then
    echo "Stopping nginx..."
    nginx -s stop 2>/dev/null || sudo nginx -s stop 2>/dev/null || true
    echo "✓ Nginx stopped"
else
    echo "Nginx not running"
fi

# Clean up nginx PID file
if [ -f "$PROJECT_ROOT/nginx.pid" ]; then
    rm -f "$PROJECT_ROOT/nginx.pid"
fi

# Stop Ngrok
if pgrep ngrok > /dev/null; then
    echo "Stopping ngrok..."
    pkill ngrok
    echo "✓ Ngrok stopped"
else
    echo "Ngrok not running"
fi

# Clean up generated config
if [ -f "$PROJECT_ROOT/nginx.conf.generated" ]; then
    rm -f "$PROJECT_ROOT/nginx.conf.generated"
fi

echo ""
echo "✓ All services stopped"
