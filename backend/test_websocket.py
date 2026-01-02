#!/usr/bin/env python3
"""Test WebSocket endpoint for data polling"""

import socketio
import time

# Create a Socket.IO client
sio = socketio.Client()

@sio.event
def connect():
    print('Connected to server')
    # Send session_id message
    sio.send('session_id 74f2a299-ba8b-4a4a-9a87-6857d1ad9293')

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
    try:
        # Connect to the server
        sio.connect('http://localhost:5000')
        
        # Wait a moment for session_id to be processed
        time.sleep(0.5)
        
        # Request data polling
        sio.send('data music status')
        
        # Keep connection alive for 10 seconds to see polling results
        time.sleep(10)
        
        sio.disconnect()
    except Exception as e:
        print(f'Error: {e}')
