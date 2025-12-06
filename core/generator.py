import secrets
import string

def generate_password(length=16, use_symbols=True, use_numbers=True):
    letters = string.ascii_letters
    digits = string.digits if use_numbers else ""
    symbols = "!@#$%^&*()-_=+[]{}" if use_symbols else ""

    char_pool = letters + digits + symbols

    if not char_pool:
        char_pool = letters  # fallback

    return ''.join(secrets.choice(char_pool) for _ in range(length))
