"""
Encryption/decryption utilities for NTFY Chat
"""

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend
import base64

def derive_key(password: str) -> bytes:
    """Derive a Fernet key from a password string"""
    if not password:
        return None
    
    # Use SHA256 to derive a 32-byte key from the password
    digest = hashes.Hash(hashes.SHA256(), backend=default_backend())
    digest.update(password.encode('utf-8'))
    key = digest.finalize()
    
    # Fernet requires a URL-safe base64-encoded 32-byte key
    return base64.urlsafe_b64encode(key)

def encrypt_message(message: str, key: str) -> str:
    """Encrypt a message using the provided key"""
    if not key:
        return message  # No encryption if no key
    
    try:
        fernet_key = derive_key(key)
        fernet = Fernet(fernet_key)
        encrypted = fernet.encrypt(message.encode('utf-8'))
        # Return as base64 string for easy JSON encoding
        return base64.urlsafe_b64encode(encrypted).decode('utf-8')
    except Exception:
        # If encryption fails, return original message
        return message

def decrypt_message(encrypted_message: str, key: str) -> str:
    """Decrypt a message using the provided key. Returns original if decryption fails."""
    if not key:
        return encrypted_message  # No decryption if no key
    
    try:
        fernet_key = derive_key(key)
        fernet = Fernet(fernet_key)
        
        # Try to decode as base64 first
        try:
            encrypted_bytes = base64.urlsafe_b64decode(encrypted_message.encode('utf-8'))
        except Exception:
            # If it's not base64, might be plain text, return as-is
            return encrypted_message
        
        decrypted = fernet.decrypt(encrypted_bytes)
        return decrypted.decode('utf-8')
    except Exception:
        # Decryption failed - could be wrong key, wrong format, or plain text
        # Return the encrypted message as-is (will show as gibberish)
        return encrypted_message

def is_encrypted(message: str) -> bool:
    """Check if a message appears to be encrypted (base64-like)"""
    if not message:
        return False
    
    try:
        # Try to decode as base64 - if it works, might be encrypted
        decoded = base64.urlsafe_b64decode(message.encode('utf-8'))
        # Check if it's a reasonable length and looks like encrypted data
        return len(decoded) > 0 and len(message) > 20
    except Exception:
        return False

