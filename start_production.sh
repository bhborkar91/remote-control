#!/bin/bash

# Production startup script for remote-control
# This script:
# 1. Builds the frontend to static files
# 2. Starts the backend with Gunicorn WSGI server
# 3. Configures and starts Nginx to serve both
# 4. Optionally exposes via ngrok

set -e  # Exit on error

# Parse command line arguments
USE_NGROK=false
NGROK_SUBDOMAIN=""

while [[ $# -gt 0 ]]; do
    case $1 in
        --ngrok)
            USE_NGROK=true
            shift
            ;;
        --ngrok-subdomain)
            NGROK_SUBDOMAIN="$2"
            shift 2
            ;;
        --help)
            echo "Usage: $0 [OPTIONS]"
            echo ""
            echo "Options:"
            echo "  --ngrok              Enable ngrok to expose the server publicly"
            echo "  --ngrok-subdomain    Set ngrok subdomain (requires paid account)"
            echo "  --help               Show this help message"
            echo ""
            echo "Environment variables:"
            echo "  BACKEND_PORT         Backend server port (default: 5000)"
            echo "  NGINX_PORT           Nginx port (default: 80)"
            echo "  WORKERS              Number of Gunicorn workers (default: 4)"
            echo "  LOG_LEVEL            Logging level (default: info)"
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            echo "Use --help for usage information"
            exit 1
            ;;
    esac
done

# Set default values
export MODE=production
export BACKEND_PORT=${BACKEND_PORT:-5000}
export NGINX_PORT=${NGINX_PORT:-80}
export WORKERS=${WORKERS:-4}
export LOG_LEVEL=${LOG_LEVEL:-info}

# Get the project root directory
PROJECT_ROOT="$(cd "$(dirname "$0")" && pwd)"
BACKEND_DIR="$PROJECT_ROOT/backend"
FRONTEND_DIR="$PROJECT_ROOT/frontend"

echo "========================================="
echo "Remote Control Production Deployment"
echo "========================================="
echo ""

# Step 1: Build Frontend
echo "Step 1: Building frontend..."
cd "$FRONTEND_DIR"

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "Installing frontend dependencies..."
    npm install
fi

# Build frontend
echo "Building frontend static files..."
npm run build

if [ ! -d "dist" ]; then
    echo "Error: Frontend build failed - dist directory not found"
    exit 1
fi

echo "✓ Frontend built successfully"
echo ""

# Step 2: Setup Backend
echo "Step 2: Setting up backend..."
cd "$BACKEND_DIR"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install/update dependencies
echo "Installing backend dependencies..."
pip install -q -r requirements.txt

echo "✓ Backend dependencies installed"
echo ""

# Step 3: Configure Nginx
echo "Step 3: Configuring Nginx..."
cd "$PROJECT_ROOT"

# Update nginx config with actual paths
NGINX_CONF="$PROJECT_ROOT/nginx.conf"
NGINX_CONF_GENERATED="$PROJECT_ROOT/nginx.conf.generated"

# Generate nginx config with actual paths
sed "s|__PROJECT_ROOT__|$PROJECT_ROOT|g" "$NGINX_CONF" > "$NGINX_CONF_GENERATED"
sed -i "s|listen 80;|listen $NGINX_PORT;|g" "$NGINX_CONF_GENERATED"
sed -i "s|127.0.0.1:5000|127.0.0.1:$BACKEND_PORT|g" "$NGINX_CONF_GENERATED"

# Check if nginx is installed
if ! command -v nginx &> /dev/null; then
    echo "Error: nginx is not installed"
    echo "Install it with: sudo apt-get install nginx (Ubuntu/Debian)"
    echo "              or: sudo yum install nginx (CentOS/RHEL)"
    echo "              or: brew install nginx (macOS)"
    exit 1
fi

# Check if we need sudo for nginx
NGINX_CMD="nginx"
if [ "$NGINX_PORT" -lt 1024 ] && [ "$(id -u)" -ne 0 ]; then
    echo "Note: Port $NGINX_PORT requires sudo privileges"
    NGINX_CMD="sudo nginx"
fi

# Stop existing nginx if running
$NGINX_CMD -s stop 2>/dev/null || true

echo "✓ Nginx configured"
echo ""

# Step 4: Start Backend
echo "Step 4: Starting backend server..."
cd "$BACKEND_DIR"

# Kill any existing gunicorn process
pkill -f "gunicorn.*app:app" 2>/dev/null || true

# Start Gunicorn in background
gunicorn \
    --config gunicorn_config.py \
    --bind "127.0.0.1:$BACKEND_PORT" \
    --workers "$WORKERS" \
    --worker-class geventwebsocket.gunicorn.workers.GeventWebSocketWorker \
    --log-level "$LOG_LEVEL" \
    --access-logfile - \
    --error-logfile - \
    --daemon \
    --pid "$PROJECT_ROOT/gunicorn.pid" \
    app:app

# Wait for backend to start
echo -n "Waiting for backend to be ready"
for i in {1..30}; do
    if curl -s http://127.0.0.1:$BACKEND_PORT/health > /dev/null 2>&1; then
        echo " ✓"
        break
    fi
    echo -n "."
    sleep 1
    if [ $i -eq 30 ]; then
        echo " ✗"
        echo "Error: Backend failed to start"
        exit 1
    fi
done

echo "✓ Backend started on port $BACKEND_PORT"
echo ""

# Step 5: Start Nginx
echo "Step 5: Starting Nginx..."
$NGINX_CMD -c "$NGINX_CONF_GENERATED"

# Verify nginx started
sleep 2
if curl -s http://localhost:$NGINX_PORT/health > /dev/null 2>&1; then
    echo "✓ Nginx started on port $NGINX_PORT"
else
    echo "Warning: Nginx may not have started correctly"
fi
echo ""

# Step 6: Optional ngrok
if [ "$USE_NGROK" = true ]; then
    echo "Step 6: Setting up ngrok..."
    
    # Check if ngrok is installed
    if ! command -v ngrok &> /dev/null; then
        echo "Error: ngrok is not installed"
        echo "Install it from: https://ngrok.com/download"
        echo "Then authenticate with: ngrok authtoken YOUR_TOKEN"
        exit 1
    fi
    
    # Kill existing ngrok
    pkill ngrok 2>/dev/null || true
    sleep 2
    
    # Start ngrok
    if [ -n "$NGROK_SUBDOMAIN" ]; then
        echo "Starting ngrok with subdomain: $NGROK_SUBDOMAIN"
        ngrok http $NGINX_PORT --subdomain="$NGROK_SUBDOMAIN" > /dev/null 2>&1 &
    else
        echo "Starting ngrok..."
        ngrok http $NGINX_PORT > /dev/null 2>&1 &
    fi
    
    # Wait for ngrok to start
    echo -n "Waiting for ngrok to be ready"
    for i in {1..20}; do
        if curl -s http://localhost:4040/api/tunnels > /dev/null 2>&1; then
            echo " ✓"
            break
        fi
        echo -n "."
        sleep 1
    done
    
    # Get ngrok URL
    sleep 2
    NGROK_URL=$(curl -s http://localhost:4040/api/tunnels | grep -o '"public_url":"https://[^"]*' | head -1 | cut -d'"' -f4)
    
    if [ -n "$NGROK_URL" ]; then
        echo "✓ Ngrok tunnel established!"
        echo ""
        echo "Public URL: $NGROK_URL"
        echo "Ngrok dashboard: http://localhost:4040"
    else
        echo "Warning: Could not retrieve ngrok URL"
        echo "Check ngrok dashboard at: http://localhost:4040"
    fi
    echo ""
fi

# Summary
echo "========================================="
echo "✓ Deployment Complete!"
echo "========================================="
echo ""
echo "Services:"
echo "  Frontend + Backend: http://localhost:$NGINX_PORT"
echo "  Backend API:        http://localhost:$NGINX_PORT/api/"
echo "  Health Check:       http://localhost:$NGINX_PORT/health"
if [ "$USE_NGROK" = true ] && [ -n "$NGROK_URL" ]; then
    echo "  Public URL:         $NGROK_URL"
fi
echo ""
echo "Management Commands:"
echo "  Stop backend:  kill \$(cat $PROJECT_ROOT/gunicorn.pid)"
echo "  Stop nginx:    $NGINX_CMD -s stop"
if [ "$USE_NGROK" = true ]; then
    echo "  Stop ngrok:    pkill ngrok"
fi
echo "  View logs:     tail -f $PROJECT_ROOT/nginx.access.log"
echo ""
echo "Press Ctrl+C to view status, or use commands above to stop services"
echo ""

# Keep script running to show logs
tail -f "$PROJECT_ROOT/nginx.access.log" 2>/dev/null || tail -f /dev/null
