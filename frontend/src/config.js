// API configuration that adapts to environment
// In production (when built), it will use relative URLs (proxied by nginx)
// In development, it will use localhost:5000

const isDevelopment = import.meta.env.DEV;

export const API_BASE_URL = isDevelopment 
  ? 'http://localhost:5000' 
  : '/api';

export const SOCKET_URL = isDevelopment
  ? 'http://localhost:5000'
  : window.location.origin;

export default {
  API_BASE_URL,
  SOCKET_URL,
};
