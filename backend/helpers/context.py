from typing import Dict, Any
import json
import os
import pickle
from pathlib import Path

# Path for persistent session storage
_SESSION_STORAGE_PATH = Path(__file__).parent / '.session_storage.pkl'

# Server-side storage for non-serializable session data
_server_session_storage = {}

def _load_session_storage():
    """Load session storage from disk."""
    global _server_session_storage
    if _SESSION_STORAGE_PATH.exists():
        try:
            with open(_SESSION_STORAGE_PATH, 'rb') as f:
                _server_session_storage = pickle.load(f)
                print(f"Loaded session storage with {len(_server_session_storage)} sessions")
        except Exception as e:
            print(f"Failed to load session storage: {e}")
            _server_session_storage = {}

def _save_session_storage():
    """Save session storage to disk."""
    try:
        with open(_SESSION_STORAGE_PATH, 'wb') as f:
            pickle.dump(_server_session_storage, f)
    except Exception as e:
        print(f"Failed to save session storage: {e}")

# Load storage on module import
_load_session_storage()

def has_session(session_id: str) -> bool:
    """Check if a session exists in storage."""
    return session_id in _server_session_storage

def get_session_data(session_id: str) -> Dict:
    """Get session data for a given session ID."""
    return _server_session_storage.get(session_id, {})

def initialize_session(session_id: str):
    """Initialize a new session if it doesn't exist."""
    if session_id not in _server_session_storage:
        _server_session_storage[session_id] = {}

def _is_serializable(obj: Any) -> bool:
    """Check if an object is JSON serializable."""
    # Check for objects with __getstate__ method (custom serialization)
    if hasattr(obj, '__getstate__'):
        return True
    
    try:
        json.dumps(obj)
        return True
    except (TypeError, ValueError):
        return False

class Context:
    def __init__(self, session: Dict, request_data: Dict = None):
        self.session = session
        self.request_data = request_data or {}
        
        # Get or create session ID
        if '_session_id' not in self.session:
            import uuid
            self.session['_session_id'] = str(uuid.uuid4())
        
        self._session_id = self.session['_session_id']
        
        # Initialize server-side storage for this session if needed
        if self._session_id not in _server_session_storage:
            _server_session_storage[self._session_id] = {}
    
    def get_session(self, key: str, default=None):
        """Get a value from the session (server-side storage)"""
        return _server_session_storage[self._session_id].get(key, default)
    
    def set_session(self, key: str, value: Any):
        """
        Store a value in the session (server-side storage).
        
        Args:
            key: The session key
            value: The value to store (must be JSON serializable)
            
        Raises:
            TypeError: If the value is not JSON serializable
        """
        if not _is_serializable(value):
            raise TypeError(
                f"Cannot store non-serializable object of type {type(value).__name__} in session. "
                f"Object must be JSON serializable or implement __getstate__ method."
            )
        _server_session_storage[self._session_id][key] = value
    
    def save(self):
        """Save the current session state to disk."""
        _save_session_storage()  # Persist server-side storage to disk
    
    def get_data(self, key: str, default=None):
        """Get a value from the request body"""
        return self.request_data.get(key, default)
