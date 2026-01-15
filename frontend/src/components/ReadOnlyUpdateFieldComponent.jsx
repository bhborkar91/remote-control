import { useEffect, useRef, useState } from 'react';
import { io } from 'socket.io-client';
import './FormRenderer.css';
import { SOCKET_URL, API_BASE_URL } from '../config';

const DISCONNECT_THRESHOLD = 3; // Switch to long polling after 3 disconnects
const POLLING_INTERVAL = 1000; // Poll every 1 second

function ReadOnlyUpdateFieldComponent({ field, value, onValueUpdate, onRefresh }) {
  const socketRef = useRef(null);
  const disconnectCountRef = useRef(0);
  const pollingIntervalRef = useRef(null);
  const [connectionMode, setConnectionMode] = useState('websocket'); // 'websocket' or 'polling'

  useEffect(() => {
    if (!field.appname || !field.data_key) return;

    let socket = null;
    let isActive = true;

    // Long polling function
    const startLongPolling = async () => {
      if (!isActive) return;
      
      console.log(`Starting long polling for ${field.name}`);
      setConnectionMode('polling');
      
      const poll = async () => {
        if (!isActive) return;
        
        try {
          const token = localStorage.getItem('auth_token');
          if (!token) {
            console.error(`No auth token found for ${field.name}`);
            return;
          }

          const response = await fetch(
            `${API_BASE_URL}/apps/${field.appname}/data/${field.data_key}`,
            {
              headers: {
                'Authorization': `Bearer ${token}`
              }
            }
          );

          if (!response.ok) {
            if (response.status === 401) {
              console.error('Authentication failed. Please re-login.');
              return;
            }
            throw new Error('Failed to fetch data');
          }

          const data = await response.json();
          if (isActive) {
            onValueUpdate(field.name, data.result || '');
            if (data.refresh === true && onRefresh) {
              console.log(`Refresh flag received for ${field.name}, triggering app refresh`);
              onRefresh();
            }
          }
        } catch (error) {
          console.error(`Long polling error for ${field.name}:`, error);
        }
      };

      // Initial poll
      await poll();
      
      // Set up interval for subsequent polls
      pollingIntervalRef.current = setInterval(poll, POLLING_INTERVAL);
    };

    // Stop long polling
    const stopLongPolling = () => {
      if (pollingIntervalRef.current) {
        clearInterval(pollingIntervalRef.current);
        pollingIntervalRef.current = null;
      }
    };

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
        socket = io(SOCKET_URL, {
          autoConnect: false
        });
        socketRef.current = socket;

        socket.on('connect', () => {
          console.log(`Connected to WebSocket for ${field.name}`);
          disconnectCountRef.current = 0; // Reset disconnect count on successful connect
          setConnectionMode('websocket');
          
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
          disconnectCountRef.current += 1;
          
          if (disconnectCountRef.current >= DISCONNECT_THRESHOLD) {
            console.warn(`WebSocket disconnected ${disconnectCountRef.current} times for ${field.name}. Switching to long polling.`);
            if (socket) {
              socket.disconnect();
              socket = null;
              socketRef.current = null;
            }
            startLongPolling();
          }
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
      stopLongPolling();
      if (socketRef.current) {
        socketRef.current.disconnect();
        socketRef.current = null;
      }
    };
  }, [field.appname, field.data_key, field.name]); // Removed onValueUpdate from dependencies

  return (
    <div className="field">
      <label>
        {field.name}
        {connectionMode === 'polling' && (
          <span className="connection-mode-badge" title="Using long polling due to WebSocket issues">
            {' '}(polling)
          </span>
        )}
      </label>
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
