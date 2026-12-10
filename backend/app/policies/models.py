import time

from enum import Enum

from sqlalchemy import (
    String,
    Text,
    Integer,
    ForeignKey,
    UniqueConstraint,
    CheckConstraint,
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
)

from app.policies.database import Base


class VersionState(str, Enum):
    """Possible policy document processing states."""

    PENDING = "pending"
    PROCESSING = "processing"
    READY = "ready"
    FAILED = "failed"
    SUPERSEDED = "superseded"


class Policy(Base):
    """Permanent identity and metadata of a policy."""

    __tablename__ = "policies"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
    )

    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # No version is active until publication succeeds.
    active_version_id: Mapped[str | None] = mapped_column(
        String(36),
        nullable=True,
        default=None,
    )

    created_at: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=lambda: int(time.time()),
    )


class PolicyVersion(Base):
    """An individual version of a policy document."""

    __tablename__ = "policy_versions"

    __table_args__ = (
        UniqueConstraint(
            "policy_id",
            "version_number",
            name="uq_policy_version_number",
        ),
        CheckConstraint(
            "version_number >= 1",
            name="ck_version_number",
        ),
        CheckConstraint(
            "file_size > 0",
            name="ck_file_size",
        ),
        CheckConstraint(
            "state IN "
            "('pending', 'processing', 'ready', "
            "'failed', 'superseded')",
            name="ck_version_state",
        ),
    )

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
    )

    policy_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("policies.id"),
        nullable=False,
        index=True,
    )

    version_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    state: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default=VersionState.PENDING.value,
    )

    original_filename: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    storage_path: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        unique=True,
    )

    file_size: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    sha256: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
    )

    created_at: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=lambda: int(time.time()),
    )