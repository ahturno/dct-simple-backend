import os
import bcrypt
from cryptography.fernet import Fernet
from fastapi import HTTPException, status

from app.core.config import settings


class SecurityToolkit:
    """
    A unified security toolkit for password hashing and symmetric encryption.
    - Uses bcrypt for password hashing (secure, salted, non-reversible)
    - Uses Fernet for encryption/decryption (AES-based, reversible with secret key)
    """

    def __init__(self, secret_key: str | None = None):
        # Use provided key or environment variable
        secret_key = secret_key or settings.SECRET_KEY
        if not secret_key:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Missing APP_SECRET_KEY environment variable for encryption.",
            )

        # Fernet expects bytes key
        self._fernet = Fernet(secret_key.encode() if isinstance(secret_key, str) else secret_key)

    # -------------------- PASSWORD HASHING --------------------
    def hash(self, password: str) -> str:
        """Hash a password (bcrypt automatically generates a salt)."""
        hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt(rounds=12))
        return hashed.decode("utf-8")

    def verify_hash(self, plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its bcrypt hash."""
        return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))

    # -------------------- ENCRYPTION / DECRYPTION --------------------
    def encrypt(self, data: str) -> str:
        """Encrypt data with Fernet secret key."""
        return self._fernet.encrypt(data.encode()).decode()

    def decrypt(self, token: str) -> str:
        """Decrypt data with Fernet secret key."""
        try:
            return self._fernet.decrypt(token.encode()).decode()
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or corrupted encrypted data.",
            )
