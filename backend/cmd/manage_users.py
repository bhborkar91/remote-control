#!/usr/bin/env python3
"""
Command-line tool to manage users.
Usage: 
    python manage_users.py add <username> <password>
    python manage_users.py remove <username>
    python manage_users.py list
    python manage_users.py change-password <username>
"""

import sys
import getpass
from pathlib import Path

# Add parent directory to path to import auth_service
sys.path.insert(0, str(Path(__file__).parent.parent))

from auth_service import AuthService

def print_usage():
    """Print usage information."""
    print(__doc__)

def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print_usage()
        sys.exit(1)
    
    command = sys.argv[1]
    auth_service = AuthService()
    
    if command == "add":
        if len(sys.argv) < 3:
            print("Usage: manage_users.py add <username> [password]")
            sys.exit(1)
        
        username = sys.argv[2]
        
        # Get password from command line or prompt
        if len(sys.argv) >= 4:
            password = sys.argv[3]
        else:
            password = getpass.getpass(f"Enter password for {username}: ")
            password_confirm = getpass.getpass("Confirm password: ")
            if password != password_confirm:
                print("Passwords do not match.")
                sys.exit(1)
        
        if auth_service.add_user(username, password):
            print(f"User '{username}' added successfully.")
        else:
            print(f"User '{username}' already exists.")
            sys.exit(1)
    
    elif command == "remove":
        if len(sys.argv) < 3:
            print("Usage: manage_users.py remove <username>")
            sys.exit(1)
        
        username = sys.argv[2]
        
        confirm = input(f"Are you sure you want to remove user '{username}'? (yes/no): ")
        if confirm.lower() != 'yes':
            print("Cancelled.")
            sys.exit(0)
        
        if auth_service.remove_user(username):
            print(f"User '{username}' removed successfully.")
        else:
            print(f"User '{username}' not found.")
            sys.exit(1)
    
    elif command == "list":
        users = auth_service.list_users()
        if users:
            print(f"\nTotal users: {len(users)}\n")
            for username in users:
                print(f"  - {username}")
        else:
            print("No users found.")
    
    elif command == "change-password":
        if len(sys.argv) < 3:
            print("Usage: manage_users.py change-password <username>")
            sys.exit(1)
        
        username = sys.argv[2]
        
        old_password = getpass.getpass("Enter current password: ")
        new_password = getpass.getpass("Enter new password: ")
        new_password_confirm = getpass.getpass("Confirm new password: ")
        
        if new_password != new_password_confirm:
            print("Passwords do not match.")
            sys.exit(1)
        
        if auth_service.change_password(username, old_password, new_password):
            print(f"Password changed successfully for user '{username}'.")
        else:
            print("Authentication failed or user not found.")
            sys.exit(1)
    
    else:
        print(f"Unknown command: {command}")
        print_usage()
        sys.exit(1)

if __name__ == '__main__':
    main()
