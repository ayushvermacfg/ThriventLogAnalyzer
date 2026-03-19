import os
import re
from cryptography.fernet import Fernet
from ..config import FERNET_KEY_PATH

def get_or_create_fernet_key():
    """Get or create Fernet key for password encryption."""
    if FERNET_KEY_PATH.exists():
        with open(FERNET_KEY_PATH, 'rb') as f:
            return f.read()
    else:
        key = Fernet.generate_key()
        FERNET_KEY_PATH.parent.mkdir(exist_ok=True)
        with open(FERNET_KEY_PATH, 'wb') as f:
            f.write(key)
        return key

def encrypt_password(password: str) -> str:
    """Encrypt a password using Fernet."""
    key = get_or_create_fernet_key()
    cipher = Fernet(key)
    return cipher.encrypt(password.encode()).decode()

def decrypt_password(encrypted_password: str) -> str:
    """Decrypt a password using Fernet."""
    key = get_or_create_fernet_key()
    cipher = Fernet(key)
    return cipher.decrypt(encrypted_password.encode()).decode()

def mask_query_text(query_text: str) -> str:
    """
    Mask sensitive literals in SQL query text.
    Replaces string literals and numbers with placeholders.
    """
    if not query_text:
        return query_text
    
    # Replace single-quoted strings with ?
    masked = re.sub(r"'[^']*'", "'?'", query_text)
    # Replace double-quoted strings (for DB2)
    masked = re.sub(r'"[^"]*"', '"?"', masked)
    # Replace hex or numeric patterns after = or IN
    masked = re.sub(r'=\s*\d+', '= ?', masked)
    
    return masked
