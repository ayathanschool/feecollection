"""
Authentication and authorization helpers
"""
from fastapi import HTTPException
import hashlib

def hash_password(password: str) -> str:
    """Hash a password using SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    # Check if password is already hashed (for migration from plain text)
    if len(hashed_password) == 64:  # SHA256 produces 64 char hex string
        return hash_password(plain_password) == hashed_password
    else:
        # Direct comparison for plain text (for backward compatibility)
        return plain_password == hashed_password

def verify_api_key(key: str, expected_key: str):
    """Verify API key"""
    if not key or key != expected_key:
        raise HTTPException(status_code=401, detail="invalid_api_key")
