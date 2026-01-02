from typing import Dict, Any

# Server-side storage for non-serializable session data
_server_session_storage = {}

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
        """Store a value in the session (server-side storage)"""
        _server_session_storage[self._session_id][key] = value
    
    def get_data(self, key: str, default=None):
        """Get a value from the request body"""
        return self.request_data.get(key, default)
