#!/usr/bin/env python3
"""
Command-line tool to inspect the session storage file.
Usage: python inspect_session.py [session_id]
"""

import pickle
import sys
from pathlib import Path
from pprint import pprint

# Session storage path - now in helpers directory
SESSION_STORAGE_PATH = Path(__file__).parent.parent / 'helpers' / '.session_storage.pkl'

def load_sessions():
    """Load all sessions from disk."""
    if not SESSION_STORAGE_PATH.exists():
        print(f"Session storage file not found: {SESSION_STORAGE_PATH}")
        return {}
    
    try:
        with open(SESSION_STORAGE_PATH, 'rb') as f:
            return pickle.load(f)
    except Exception as e:
        print(f"Error loading session storage: {e}")
        return {}

def inspect_object(obj, indent=0):
    """Pretty print an object, handling custom classes."""
    prefix = "  " * indent
    
    if hasattr(obj, '__dict__'):
        print(f"{prefix}{obj.__class__.__name__}:")
        for key, value in obj.__dict__.items():
            print(f"{prefix}  {key}:", end=" ")
            if hasattr(value, '__dict__'):
                print()
                inspect_object(value, indent + 2)
            else:
                print(repr(value))
    else:
        print(f"{prefix}{repr(obj)}")

def list_sessions(sessions):
    """List all session IDs and their data."""
    if not sessions:
        print("No sessions found.")
        return
    
    print(f"\nTotal sessions: {len(sessions)}\n")
    
    for session_id, session_data in sessions.items():
        print(f"Session ID: {session_id}")
        print(f"  Keys: {list(session_data.keys())}")
        
        for key, value in session_data.items():
            print(f"  {key}:", end=" ")
            if hasattr(value, '__dict__'):
                print()
                inspect_object(value, indent=2)
            else:
                print(repr(value))
        print()

def inspect_session(sessions, session_id):
    """Inspect a specific session."""
    if session_id not in sessions:
        print(f"Session ID '{session_id}' not found.")
        print(f"Available sessions: {list(sessions.keys())}")
        return
    
    print(f"\nSession ID: {session_id}\n")
    session_data = sessions[session_id]
    
    for key, value in session_data.items():
        print(f"{key}:")
        if hasattr(value, '__dict__'):
            inspect_object(value, indent=1)
        else:
            pprint(value, indent=2)
        print()

def main():
    """Main entry point."""
    sessions = load_sessions()
    
    if len(sys.argv) > 1:
        # Inspect specific session
        session_id = sys.argv[1]
        inspect_session(sessions, session_id)
    else:
        # List all sessions
        list_sessions(sessions)

if __name__ == '__main__':
    main()
