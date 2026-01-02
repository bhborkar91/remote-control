import json
import jwt
import bcrypt
import os
from pathlib import Path
from typing import Optional, Dict

class AuthService:
    """Service for user authentication and management."""
    
    def __init__(self, users_file: str = None, jwt_secret: str = None):
        """
        Initialize the authentication service.
        
        Args:
            users_file: Path to JSON file storing user credentials
            jwt_secret: Secret key for JWT token generation
        """
        self.users_file = Path(users_file) if users_file else Path(__file__).parent / 'users.json'
        self.jwt_secret = jwt_secret or os.environ.get('JWT_SECRET', 'jwt-secret-key-change-in-production')
        self._ensure_users_file()
    
    def _ensure_users_file(self):
        """Ensure the users file exists."""
        if not self.users_file.exists():
            # Create file with empty users dict
            self._save_users({})
    
    def _load_users(self) -> Dict[str, str]:
        """Load users from JSON file."""
        try:
            with open(self.users_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading users: {e}")
            return {}
    
    def _save_users(self, users: Dict[str, str]):
        """Save users to JSON file."""
        try:
            with open(self.users_file, 'w') as f:
                json.dump(users, f, indent=2)
        except Exception as e:
            print(f"Error saving users: {e}")
    
    def _hash_password(self, password: str) -> str:
        """Hash a password using bcrypt."""
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')
    
    def _verify_password(self, password: str, hashed: str) -> bool:
        """Verify a password against its hash."""
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
    
    def add_user(self, username: str, password: str) -> bool:
        """
        Add a new user to the system.
        
        Args:
            username: Username for the new user
            password: Plain text password (will be hashed)
        
        Returns:
            bool: True if user was added, False if user already exists
        """
        if not username or not password:
            raise ValueError("Username and password cannot be empty")
        
        users = self._load_users()
        
        if username in users:
            return False
        
        users[username] = self._hash_password(password)
        self._save_users(users)
        return True
    
    def login(self, username: str, password: str) -> Optional[str]:
        """
        Authenticate user and return JWT token.
        
        Args:
            username: Username to authenticate
            password: Plain text password
        
        Returns:
            str: JWT token if authentication successful, None otherwise
        """
        if not username or not password:
            return None
        
        users = self._load_users()
        
        if username not in users:
            return None
        
        if not self._verify_password(password, users[username]):
            return None
        
        # Create JWT token
        token = jwt.encode({
            'session_id': username,
            'username': username
        }, self.jwt_secret, algorithm='HS256')
        
        return token
    
    def verify_token(self, token: str) -> Optional[Dict[str, str]]:
        """
        Verify a JWT token and return its payload.
        
        Args:
            token: JWT token to verify
        
        Returns:
            dict: Token payload if valid, None otherwise
        """
        try:
            payload = jwt.decode(token, self.jwt_secret, algorithms=['HS256'])
            return payload
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None
    
    def remove_user(self, username: str) -> bool:
        """
        Remove a user from the system.
        
        Args:
            username: Username to remove
        
        Returns:
            bool: True if user was removed, False if user not found
        """
        users = self._load_users()
        
        if username not in users:
            return False
        
        del users[username]
        self._save_users(users)
        return True
    
    def change_password(self, username: str, old_password: str, new_password: str) -> bool:
        """
        Change a user's password.
        
        Args:
            username: Username
            old_password: Current password
            new_password: New password
        
        Returns:
            bool: True if password was changed, False if authentication failed
        """
        users = self._load_users()
        
        if username not in users:
            return False
        
        if not self._verify_password(old_password, users[username]):
            return False
        
        users[username] = self._hash_password(new_password)
        self._save_users(users)
        return True
    
    def list_users(self) -> list:
        """
        Get list of all usernames.
        
        Returns:
            list: List of usernames
        """
        users = self._load_users()
        return list(users.keys())
