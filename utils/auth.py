"""
Authentication utilities for NovaOps
"""

import os
import json
from typing import Optional, Dict, Any

def load_credentials(cred_file: str = "config/credentials.json") -> Dict[str, Any]:
    """Load credentials from file"""
    if os.path.exists(cred_file):
        with open(cred_file, 'r') as f:
            return json.load(f)
    return {}

def get_api_key(service: str) -> Optional[str]:
    """Get API key for a service"""
    # Try environment variable first
    env_key = f"{service.upper()}_API_KEY"
    if env_key in os.environ:
        return os.environ[env_key]
    
    # Try credentials file
    creds = load_credentials()
    return creds.get(service, {}).get('api_key')

def validate_token(token: str) -> bool:
    """Validate an authentication token"""
    # Implement token validation logic here
    return bool(token and len(token) > 32)

def generate_token() -> str:
    """Generate a new authentication token"""
    import secrets
    return secrets.token_urlsafe(32)

def hash_password(password: str) -> str:
    """Hash a password"""
    import hashlib
    import uuid
    salt = uuid.uuid4().hex
    return hashlib.sha256(salt.encode() + password.encode()).hexdigest() + ':' + salt

def check_password(hashed_password: str, user_password: str) -> bool:
    """Check if a password matches its hash"""
    password, salt = hashed_password.split(':')
    return password == hashlib.sha256(salt.encode() + user_password.encode()).hexdigest() 