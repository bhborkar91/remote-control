import { useEffect, useRef } from 'react';
import { io } from 'socket.io-client';
import './FormRenderer.css';

const API_BASE_URL = 'http://localhost:5000';

function ReadOnlyUpdateFieldComponent({ field, value, onValueUpdate }) {
  const socketRef = useRef(null);

  useEffect(() => {
    if (!field.appname || !field.data_key) return;

    let socket = null;
    let isActive = true;

    const initializeWebSocket = async () => {
      try {
        // Fetch session ID from backend
        const response = await fetch(`${API_BASE_URL}/session`, {
          credentials: 'include'
        });
        
        if (!response.ok) {
          console.error(`Failed to get session ID for ${field.name}`);
          return;
        }
        
        const data = await response.json();
        const sessionId = data.session_id;
        
        console.log(`Using session ID: ${sessionId} for ${field.name}`);

        // Check if component is still mounted
        if (!isActive) return;

        // Create WebSocket connection after getting session ID
        socket = io(API_BASE_URL, {
          autoConnect: false
        });
        socketRef.current = socket;

        socket.on('connect', () => {
          console.log(`Connected to WebSocket for ${field.name}`);
          
          // Send session_id message
          socket.send(`session_id ${sessionId}`);
          
          // Send data message to start polling
          socket.send(`data ${field.appname} ${field.data_key}`);
        });

        socket.on('status', (data) => {
          console.log(`Status for ${field.name}:`, data);
        });

        socket.on('data', (data) => {
          if (data.appname === field.appname && data.key === field.data_key) {
            onValueUpdate(field.name, data.result || '');
          }
        });

        socket.on('error', (data) => {
          console.error(`Error for ${field.name}:`, data);
        });

        socket.on('disconnect', () => {
          console.log(`Disconnected from WebSocket for ${field.name}`);
        });

        // Connect after setting up all handlers
        socket.connect();

      } catch (error) {
        console.error(`Error initializing WebSocket for ${field.name}:`, error);
      }
    };

    initializeWebSocket();

    // Cleanup on unmount
    return () => {
      isActive = false;
      if (socketRef.current) {
        socketRef.current.disconnect();
        socketRef.current = null;
      }
    };
  }, [field.appname, field.data_key, field.name]); // Removed onValueUpdate from dependencies

  return (
    <div className="field">
      <label>{field.name}</label>
      <textarea
        value={value || ''}
        readOnly
        className="readonly"
        rows="10"
      />
    </div>
  );
}

export default ReadOnlyUpdateFieldComponent;
