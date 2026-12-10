from sqlalchemy import create_engine, event, URL
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import (
    POLICY_DB_PATH,
    POLICY_FILES_DIR,
)


# Build the SQLite database URL.
DATABASE_URL = URL.create(
    drivername="sqlite",
    database=str(POLICY_DB_PATH),
)


# Create the SQLAlchemy database engine.
engine = create_engine(
    DATABASE_URL,
    connect_args={
        "check_same_thread": False,
        "timeout": 10,
    },
)


@event.listens_for(engine, "connect")
def configure_sqlite(dbapi_connection, connection_record):
    """Enable SQLite foreign key enforcement."""

    cursor = dbapi_connection.cursor()

    try:
        cursor.execute("PRAGMA foreign_keys = ON")
    finally:
        cursor.close()


# Create a reusable database session factory.
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)


# Base class for all policy database models.
class Base(DeclarativeBase):
    pass


def initialize_policy_database():
    """Initialize policy storage and database tables."""

    POLICY_DB_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    POLICY_FILES_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Import models so SQLAlchemy discovers their tables.
    from app.policies import models

    Base.metadata.create_all(bind=engine)