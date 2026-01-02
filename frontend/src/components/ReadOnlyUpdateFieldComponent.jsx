import { useEffect, useRef } from 'react';
import { io } from 'socket.io-client';
import './FormRenderer.css';

const API_BASE_URL = 'http://localhost:5000';

function ReadOnlyUpdateFieldComponent({ field, value, onValueUpdate, onRefresh }) {
  const socketRef = useRef(null);

  useEffect(() => {
    if (!field.appname || !field.data_key) return;

    let socket = null;
    let isActive = true;

    const initializeWebSocket = async () => {
      try {
        // Get auth token from localStorage
        const token = localStorage.getItem('auth_token');
        
        if (!token) {
          console.error(`No auth token found for ${field.name}`);
          return;
        }

        // Check if component is still mounted
        if (!isActive) return;

        // Create WebSocket connection
        socket = io(API_BASE_URL, {
          autoConnect: false
        });
        socketRef.current = socket;

        socket.on('connect', () => {
          console.log(`Connected to WebSocket for ${field.name}`);
          
          // Send auth message with token
          socket.send(`auth ${token}`);
          
          // Send data message to start polling
          socket.send(`data ${field.appname} ${field.data_key}`);
        });

        socket.on('status', (data) => {
          console.log(`Status for ${field.name}:`, data);
        });

        socket.on('data', (data) => {
          if (data.appname === field.appname && data.key === field.data_key) {
            onValueUpdate(field.name, data.result || '');
            // Check if refresh flag is set to true
            if (data.refresh === true && onRefresh) {
              console.log(`Refresh flag received for ${field.name}, triggering app refresh`);
              onRefresh();
            }
          }
        });

        socket.on('error', (data) => {
          console.error(`Error for ${field.name}:`, data);
          // If authentication error, user might need to re-login
          if (data.message && data.message.includes('auth')) {
            console.error('WebSocket authentication failed. Please re-login.');
          }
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
