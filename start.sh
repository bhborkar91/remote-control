#!/bin/bash

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Variables to track processes
BACKEND_PID=""
FRONTEND_PID=""
SHOULD_EXIT=false

# Function to start backend
start_backend() {
    echo -e "${BLUE}Starting backend server...${NC}"
    cd backend
    ./venv/bin/python app.py &
    BACKEND_PID=$!
    cd ..
    echo -e "${GREEN}Backend started (PID: $BACKEND_PID)${NC}"
}

# Function to start frontend
start_frontend() {
    echo -e "${BLUE}Starting frontend server...${NC}"
    cd frontend
    npm run dev &
    FRONTEND_PID=$!
    cd ..
    echo -e "${GREEN}Frontend started (PID: $FRONTEND_PID)${NC}"
}

# Function to cleanup processes on exit
cleanup() {
    echo -e "\n${RED}Stopping servers...${NC}"
    SHOULD_EXIT=true
    if [ ! -z "$BACKEND_PID" ]; then
        echo -e "${BLUE}Stopping backend (PID: $BACKEND_PID)${NC}"
        kill $BACKEND_PID 2>/dev/null
    fi
    if [ ! -z "$FRONTEND_PID" ]; then
        echo -e "${BLUE}Stopping frontend (PID: $FRONTEND_PID)${NC}"
        kill $FRONTEND_PID 2>/dev/null
    fi
    exit 0
}

# Function to monitor and restart processes
monitor_processes() {
    while [ "$SHOULD_EXIT" = false ]; do
        # Check backend
        if [ ! -z "$BACKEND_PID" ] && ! kill -0 $BACKEND_PID 2>/dev/null; then
            echo -e "${YELLOW}Backend crashed! Restarting in 5 seconds...${NC}"
            sleep 5
            if [ "$SHOULD_EXIT" = false ]; then
                start_backend
            fi
        fi
        
        # Check frontend
        if [ ! -z "$FRONTEND_PID" ] && ! kill -0 $FRONTEND_PID 2>/dev/null; then
            echo -e "${YELLOW}Frontend crashed! Restarting in 5 seconds...${NC}"
            sleep 5
            if [ "$SHOULD_EXIT" = false ]; then
                start_frontend
            fi
        fi
        
        sleep 2
    done
}

# Set up trap to call cleanup on script exit
trap cleanup SIGINT SIGTERM EXIT

echo -e "${GREEN}Starting Remote Control App with auto-restart...${NC}\n"

# Start both servers
start_backend
sleep 2
start_frontend

echo -e "\n${GREEN}Both servers are running!${NC}"
echo -e "${BLUE}Backend: ${NC}http://localhost:5000"
echo -e "${BLUE}Frontend: ${NC}http://localhost:5173"
echo -e "\n${YELLOW}Auto-restart enabled: Servers will restart automatically if they crash${NC}"
echo -e "${RED}Press Ctrl+C to stop both servers${NC}\n"

# Start monitoring
monitor_processes
