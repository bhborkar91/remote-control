#!/bin/bash

# Stop script for remote-control production deployment

set -e

PROJECT_ROOT="$(cd "$(dirname "$0")" && pwd)"
BACKEND_DIR="$PROJECT_ROOT/backend"
SUPERVISORD_CONF_GENERATED="$PROJECT_ROOT/supervisord.conf.generated"

echo "Stopping Remote Control services..."
echo ""

# Stop Supervisord (which will stop all managed services)
if [ -f "$SUPERVISORD_CONF_GENERATED" ] && [ -f "$PROJECT_ROOT/supervisord.pid" ]; then
    PID=$(cat "$PROJECT_ROOT/supervisord.pid" 2>/dev/null || echo "")
    if [ -n "$PID" ] && ps -p $PID > /dev/null 2>&1; then
        echo "Stopping all services via supervisord..."
        "$BACKEND_DIR/venv/bin/supervisorctl" -c "$SUPERVISORD_CONF_GENERATED" shutdown 2>/dev/null || true
        sleep 2
        echo "✓ All services stopped"
    else
        echo "Supervisord not running (stale PID file)"
    fi
else
    echo "Supervisord not configured or not running"
fi

# Fallback: Stop individual services if they're still running
# Stop Gunicorn
if pgrep -f "gunicorn.*app:app" > /dev/null; then
    echo "Stopping remaining backend processes..."
    pkill -f "gunicorn.*app:app" 2>/dev/null || true
    echo "✓ Backend stopped"
fi

# Stop Nginx
if pgrep nginx > /dev/null; then
    echo "Stopping remaining nginx processes..."
    nginx -s stop 2>/dev/null || sudo nginx -s stop 2>/dev/null || pkill nginx 2>/dev/null || true
    echo "✓ Nginx stopped"
fi

# Stop Ngrok
if pgrep ngrok > /dev/null; then
    echo "Stopping ngrok..."
    pkill ngrok
    echo "✓ Ngrok stopped"
fi

# Clean up generated config files and PID files
echo ""
echo "Cleaning up..."
rm -f "$PROJECT_ROOT/nginx.conf.generated"
rm -f "$PROJECT_ROOT/supervisord.conf.generated"
rm -f "$PROJECT_ROOT/supervisord.pid"
rm -f "$PROJECT_ROOT/supervisor.sock"
rm -f "$PROJECT_ROOT/nginx.pid"

echo ""
echo "✓ All services stopped and cleaned up"
