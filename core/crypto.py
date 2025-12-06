import base64
from hashlib import sha256
from cryptography.fernet import Fernet

def derive_key(master_password: str):
    """
    Convert master password → 32-byte key → Fernet-safe base64 string.
    """
    hashed = sha256(master_password.encode()).digest()
    return base64.urlsafe_b64encode(hashed)

def get_cipher(master_password: str) -> Fernet:
    """
    Produce a Fernet cipher for encrypt/decrypt operations.
    """
    key = derive_key(master_password)
    return Fernet(key)
