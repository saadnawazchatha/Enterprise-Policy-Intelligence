import hashlib

from argon2 import PasswordHasher
from argon2.exceptions import (
    InvalidHashError,
    VerificationError,
)

from app.config import (
    MANAGER_USERNAME,
    MANAGER_PASSWORD_HASH,
)


# Argon2id password hashing and verification.
password_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    """Generate a secure password hash."""

    return password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """Verify a password against its stored hash."""

    if not password_hash:
        return False

    try:
        return password_hasher.verify(password_hash, password)

    except (VerificationError, InvalidHashError):
        return False


def authenticate_manager(username: str, password: str) -> bool:
    """Validate the credentials of the single manager account."""

    # Verify the password even if the username is incorrect.
    password_valid = verify_password(
        password,
        MANAGER_PASSWORD_HASH,
    )

    return username == MANAGER_USERNAME and password_valid


def hash_session_token(token: str) -> str:
    """Hash a randomly generated session token before storage."""

    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def get_account_fingerprint() -> str:
    """Invalidate existing sessions when credentials change."""

    credentials = (
        f"{MANAGER_USERNAME}:{MANAGER_PASSWORD_HASH}"
    )

    return hashlib.sha256(
        credentials.encode("utf-8")
    ).hexdigest()