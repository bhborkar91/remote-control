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
export NGINX_PORT=${NGINX_PORT:-1080}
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

echo "✓ Nginx configured"
echo ""

# Step 4: Configure Supervisord
echo "Step 4: Configuring Supervisord..."

# Generate supervisord config with actual paths
SUPERVISORD_CONF="$PROJECT_ROOT/supervisord.conf"
SUPERVISORD_CONF_GENERATED="$PROJECT_ROOT/supervisord.conf.generated"

sed "s|__PROJECT_ROOT__|$PROJECT_ROOT|g" "$SUPERVISORD_CONF" > "$SUPERVISORD_CONF_GENERATED"
sed -i "s|__BACKEND_PORT__|$BACKEND_PORT|g" "$SUPERVISORD_CONF_GENERATED"
sed -i "s|__WORKERS__|$WORKERS|g" "$SUPERVISORD_CONF_GENERATED"
sed -i "s|__LOG_LEVEL__|$LOG_LEVEL|g" "$SUPERVISORD_CONF_GENERATED"
sed -i "s|__NGINX_PORT__|$NGINX_PORT|g" "$SUPERVISORD_CONF_GENERATED"

# Configure ngrok in supervisord
if [ "$USE_NGROK" = true ]; then
    # Check if ngrok is installed
    if ! command -v ngrok &> /dev/null; then
        echo "Error: ngrok is not installed"
        echo "Install it from: https://ngrok.com/download"
        echo "Then authenticate with: ngrok authtoken YOUR_TOKEN"
        exit 1
    fi
    
    sed -i "s|__NGROK_AUTOSTART__|true|g" "$SUPERVISORD_CONF_GENERATED"
    
    if [ -n "$NGROK_SUBDOMAIN" ]; then
        sed -i "s|__NGROK_SUBDOMAIN_FLAG__|--subdomain=$NGROK_SUBDOMAIN|g" "$SUPERVISORD_CONF_GENERATED"
    else
        sed -i "s|__NGROK_SUBDOMAIN_FLAG__||g" "$SUPERVISORD_CONF_GENERATED"
    fi
else
    sed -i "s|__NGROK_AUTOSTART__|false|g" "$SUPERVISORD_CONF_GENERATED"
    sed -i "s|__NGROK_SUBDOMAIN_FLAG__||g" "$SUPERVISORD_CONF_GENERATED"
fi

echo "✓ Supervisord configured"
echo ""

# Step 5: Start all services with Supervisord
echo "Step 5: Starting all services with Supervisord..."

# Stop any existing supervisord
if [ -f "$PROJECT_ROOT/supervisord.pid" ]; then
    OLD_PID=$(cat "$PROJECT_ROOT/supervisord.pid")
    if ps -p $OLD_PID > /dev/null 2>&1; then
        echo "Stopping existing supervisord..."
        "$BACKEND_DIR/venv/bin/supervisorctl" -c "$SUPERVISORD_CONF_GENERATED" shutdown 2>/dev/null || true
        sleep 2
    fi
fi

# Function to perform health checks and display deployment info
perform_post_startup_checks() {
    # Wait for services to start
    echo -n "Waiting for services to start"
    for i in {1..30}; do
        # Check if both backend and nginx are running
        BACKEND_STATUS=$("$BACKEND_DIR/venv/bin/supervisorctl" -c "$SUPERVISORD_CONF_GENERATED" status backend 2>/dev/null | grep -c "RUNNING" || echo "0")
        NGINX_STATUS=$("$BACKEND_DIR/venv/bin/supervisorctl" -c "$SUPERVISORD_CONF_GENERATED" status nginx 2>/dev/null | grep -c "RUNNING" || echo "0")
        
        if [ "$BACKEND_STATUS" = "1" ] && [ "$NGINX_STATUS" = "1" ]; then
            echo " ✓"
            break
        fi
        echo -n "."
        sleep 1
        if [ $i -eq 30 ]; then
            echo " ✗"
            echo "Error: Services failed to start"
            echo "Check status with: $BACKEND_DIR/venv/bin/supervisorctl -c $SUPERVISORD_CONF_GENERATED status"
            exit 1
        fi
    done

    # Verify health endpoint
    sleep 2
    if curl -s http://localhost:$NGINX_PORT/health > /dev/null 2>&1; then
        echo "✓ All services started successfully"
    else
        echo "Warning: Services started but health check failed"
        echo "Check status: $BACKEND_DIR/venv/bin/supervisorctl -c $SUPERVISORD_CONF_GENERATED status"
    fi
    echo ""

    # Get ngrok URL if enabled
    NGROK_URL=""
    if [ "$USE_NGROK" = true ]; then
        echo "Waiting for ngrok tunnel..."
        sleep 3
        for i in {1..20}; do
            NGROK_URL=$(curl -s http://localhost:4040/api/tunnels 2>/dev/null | grep -o '"public_url":"https://[^"]*' | head -1 | cut -d'"' -f4 || echo "")
            if [ -n "$NGROK_URL" ]; then
                echo "✓ Ngrok tunnel established: $NGROK_URL"
                break
            fi
            sleep 1
        done
        if [ -z "$NGROK_URL" ]; then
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
        echo "  Ngrok Dashboard:    http://localhost:4040"
    fi
    echo ""
    echo "Management Commands:"
    echo "  Stop all:       $BACKEND_DIR/venv/bin/supervisorctl -c $SUPERVISORD_CONF_GENERATED shutdown"
    echo "  Status:         $BACKEND_DIR/venv/bin/supervisorctl -c $SUPERVISORD_CONF_GENERATED status"
    echo "  Restart:        $BACKEND_DIR/venv/bin/supervisorctl -c $SUPERVISORD_CONF_GENERATED restart all"
    echo "  Logs (backend): tail -f $PROJECT_ROOT/backend.log"
    echo "  Logs (nginx):   tail -f $PROJECT_ROOT/nginx.access.log"
    if [ "$USE_NGROK" = true ]; then
        echo "  Logs (ngrok):   tail -f $PROJECT_ROOT/ngrok.log"
    fi
    echo ""
    echo "Or use the stop script: ./stop_production.sh"
    echo ""

    # Show service status
    echo "Service Status:"
    "$BACKEND_DIR/venv/bin/supervisorctl" -c "$SUPERVISORD_CONF_GENERATED" status

    echo ""
    echo "========================================="
    echo "Supervisord is now running in foreground"
    echo "Press Ctrl+C to stop all services"
    echo "========================================="
    echo ""
}

# Start the post-startup checks in background
perform_post_startup_checks &

# Start supervisord in foreground (this will block and keep script running)
cd "$PROJECT_ROOT"
"$BACKEND_DIR/venv/bin/supervisord" -c "$SUPERVISORD_CONF_GENERATED"
