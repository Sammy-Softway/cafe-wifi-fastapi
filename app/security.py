from pwdlib import PasswordHash

# Uses Argon2id with secure industry-default memory/time cost parameters
password_hash = PasswordHash.recommended()

def hash_password(plain_password: str) -> str:
    """Converts a plain-text password into a salted Argon2 hash."""
    return password_hash.hash(plain_password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Checks a plain-text login password against the stored Argon2 hash."""
    return password_hash.verify(plain_password, hashed_password)
