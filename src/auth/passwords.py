import hashlib
import hmac
import os

def hash_password(password: str, salt: bytes | None = None) -> tuple[bytes, bytes]:
    """Hash a password with PBKDF2. Returns (hash, salt); a new random salt is made if none is given."""
    salt = salt if salt is not None else os.urandom(16)
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000), salt

def verify_password(password: str, password_hash: bytes, salt: bytes) -> bool:
    """True if password matches a hash made by hash_password with this salt."""
    # constant-time comparison, so response time doesn't leak how much matched
    return hmac.compare_digest(hash_password(password, salt)[0], password_hash)
