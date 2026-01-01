from typing import Dict

class Context:
    def __init__(self, session: Dict, request_data: Dict = None):
        self.session = session
        self.request_data = request_data or {}
    
    def get_session(self, key: str, default=None):
        """Get a value from the session"""
        return self.session.get(key, default)
    
    def set_session(self, key: str, value):
        """Store a value in the session"""
        self.session[key] = value
    
    def get_data(self, key: str, default=None):
        """Get a value from the request body"""
        return self.request_data.get(key, default)
