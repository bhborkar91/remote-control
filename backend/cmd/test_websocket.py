#!/usr/bin/env python3
"""
Test WebSocket endpoint for data polling with JWT authentication.
Usage: python test_websocket.py [token]
If no token provided, will attempt to login with admin/admin.
"""

import socketio
import time
import sys
import requests

API_BASE_URL = 'http://localhost:5000'

def get_auth_token():
    """Get authentication token."""
    if len(sys.argv) > 1:
        return sys.argv[1]
    
    # Try to login with default credentials
    try:
        response = requests.post(f'{API_BASE_URL}/auth', json={
            'username': 'admin',
            'password': 'admin'
        })
        if response.ok:
            data = response.json()
            token = data['token']
            print(f"Logged in successfully. Token: {token[:20]}...")
            return token
        else:
            print(f"Login failed: {response.status_code} {response.text}")
            return None
    except Exception as e:
        print(f"Error during login: {e}")
        return None

# Create a Socket.IO client
sio = socketio.Client()

@sio.event
def connect():
    print('Connected to server')
    # Send auth message with token
    token = sio.token
    sio.send(f'auth {token}')

@sio.event
def disconnect():
    print('Disconnected from server')

@sio.on('status')
def on_status(data):
    print(f'Status: {data}')

@sio.on('data')
def on_data(data):
    print(f'Data received: {data}')

@sio.on('error')
def on_error(data):
    print(f'Error: {data}')

if __name__ == '__main__':
    token = get_auth_token()
    
    if not token:
        print("No authentication token available. Exiting.")
        sys.exit(1)
    
    try:
        # Store token for use in connect handler
        sio.token = token
        
        # Connect to the server
        sio.connect(API_BASE_URL)
        
        # Wait a moment for auth to be processed
        time.sleep(0.5)
        
        # Request data polling
        print("Requesting data polling for music status...")
        sio.send('data music status')
        
        # Keep connection alive for 30 seconds to see polling results
        print("Listening for updates (30 seconds)...")
        time.sleep(30)
        
        sio.disconnect()
    except KeyboardInterrupt:
        print("\nInterrupted by user")
        sio.disconnect()
    except Exception as e:
        print(f'Error: {e}')
