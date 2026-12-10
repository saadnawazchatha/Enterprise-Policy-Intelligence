import secrets
import sqlite3
import time

from contextlib import contextmanager, closing

from app.config import (
    AUTH_DB_PATH,
    MANAGER_USERNAME,
    MANAGER_PASSWORD_HASH,
    SESSION_DURATION_SECONDS,
)

from app.auth.security import (
    hash_session_token,
    get_account_fingerprint,
)


@contextmanager
def get_connection():
    """Open and safely close a database connection."""

    with closing(
        sqlite3.connect(AUTH_DB_PATH, timeout=5)
    ) as connection:

        connection.row_factory = sqlite3.Row

        # Automatically commit or roll back transactions.
        with connection:
            yield connection


def initialize_session_database():
    """Create the authentication database and sessions table."""

    AUTH_DB_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                token_hash TEXT PRIMARY KEY,
                username TEXT NOT NULL,
                account_fingerprint TEXT NOT NULL,
                created_at INTEGER NOT NULL,
                expires_at INTEGER NOT NULL
            )
            """
        )

        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_sessions_expiry
            ON sessions (expires_at)
            """
        )

        connection.execute(
            """
            DELETE FROM sessions
            WHERE expires_at <= ?
            """,
            (int(time.time()),),
        )


def create_session(previous_token: str | None = None) -> str:
    """Create a new authenticated manager session."""

    # Generate a cryptographically secure random token.
    token = secrets.token_urlsafe(32)
    token_hash = hash_session_token(token)

    current_time = int(time.time())
    expires_at = current_time + SESSION_DURATION_SECONDS

    with get_connection() as connection:

        # Remove expired sessions.
        connection.execute(
            """
            DELETE FROM sessions
            WHERE expires_at <= ?
            """,
            (current_time,),
        )

        # Invalidate the previous session to rotate its token.
        if previous_token:
            connection.execute(
                """
                DELETE FROM sessions
                WHERE token_hash = ?
                """,
                (hash_session_token(previous_token),),
            )

        # Store only the hash, never the raw session token.
        connection.execute(
            """
            INSERT INTO sessions (
                token_hash,
                username,
                account_fingerprint,
                created_at,
                expires_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                token_hash,
                MANAGER_USERNAME,
                get_account_fingerprint(),
                current_time,
                expires_at,
            ),
        )

    return token


def validate_session(token: str | None) -> str | None:
    """Return the manager username if a session is valid."""

    if not token or not MANAGER_PASSWORD_HASH:
        return None

    current_time = int(time.time())

    with get_connection() as connection:
        session = connection.execute(
            """
            SELECT username
            FROM sessions
            WHERE token_hash = ?
                AND expires_at > ?
                AND account_fingerprint = ?
                AND username = ?
            """,
            (
                hash_session_token(token),
                current_time,
                get_account_fingerprint(),
                MANAGER_USERNAME,
            ),
        ).fetchone()

    if session is None:
        return None

    return session["username"]


def delete_session(token: str | None):
    """Invalidate a session during logout."""

    if not token:
        return

    with get_connection() as connection:
        connection.execute(
            """
            DELETE FROM sessions
            WHERE token_hash = ?
            """,
            (hash_session_token(token),),
        )