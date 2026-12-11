"""Small, additive tables in the existing SQLite policy catalog."""

from contextlib import contextmanager, closing
import msvcrt
import sqlite3

from app.config import DATA_DIR, POLICY_DB_PATH
from .database import initialize_policy_database
from .results import Reading  # register the Sprint 5 table before create_all


@contextmanager
def catalog(write=False):
    with closing(sqlite3.connect(POLICY_DB_PATH, timeout=15)) as db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
        with db:
            yield db


def install():
    initialize_policy_database()
    with catalog(True) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS passages (
                id TEXT PRIMARY KEY,
                version_id TEXT NOT NULL REFERENCES policy_versions(id),
                attempt INTEGER NOT NULL,
                seq INTEGER NOT NULL,
                body TEXT NOT NULL,
                location TEXT NOT NULL,
                related TEXT NOT NULL,
                UNIQUE(version_id, seq)
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS withdrawals (
                policy_id TEXT PRIMARY KEY,
                removed_at INTEGER NOT NULL,
                cleaned_at INTEGER
            )
        """)


@contextmanager
def exclusive():
    DATA_DIR.mkdir(exist_ok=True, parents=True)
    with (DATA_DIR / "reader.lock").open("a+b") as file:
        file.seek(0)
        try:
            msvcrt.locking(file.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            raise SystemExit("Stop the other worker for this data folder.")
        yield


def gone(db, pid):
    return db.execute(
        "SELECT 1 FROM withdrawals WHERE policy_id=?", (pid,)
    ).fetchone() is not None


CANDIDATES = """
    SELECT v.*, j.attempts AS attempt, r.block_count
    FROM policy_versions v
    JOIN policies p ON p.id=v.policy_id
    JOIN processing_jobs j ON j.version_id=v.id
    JOIN readings r ON r.version_id=v.id AND r.attempt=j.attempts
    LEFT JOIN withdrawals w ON w.policy_id=p.id
    WHERE w.policy_id IS NULL AND v.state='pending'
      AND j.state='succeeded' AND r.state='extracted'
      AND (p.active_version_id IS NULL OR p.active_version_id<>v.id)
      AND NOT EXISTS (
        SELECT 1 FROM policy_versions newer
        WHERE newer.policy_id=v.policy_id
          AND newer.version_number>v.version_number
      )
"""


def candidates():
    with catalog() as db:
        return [r["id"] for r in db.execute(CANDIDATES)]


def pending(db, vid):
    return db.execute(CANDIDATES + " AND v.id=?", (vid,)).fetchone()


def rows_for(db, vid):
    return db.execute(
        "SELECT * FROM passages WHERE version_id=? ORDER BY seq", (vid,)
    ).fetchall()