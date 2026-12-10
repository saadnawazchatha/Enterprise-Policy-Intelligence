import time

from collections import defaultdict
from typing import BinaryIO
from uuid import uuid4

from sqlalchemy import select

from app.policies.database import SessionLocal

from app.policies.models import (
    Policy,
    PolicyVersion,
    VersionState,
    ProcessingJob,
    JobState,
)

from app.policies.schemas import (
    PolicyResponse,
    PolicyVersionResponse,
    ReaderPolicyResponse,
)

from app.policies.storage import (
    store_original_document,
    remove_staged_document,
)


def build_policy_response(
    policy: Policy,
    versions: list[PolicyVersion],
) -> PolicyResponse:
    """Convert database records into a policy response."""

    return PolicyResponse(
        id=policy.id,
        title=policy.title,
        description=policy.description,
        active_version_id=policy.active_version_id,
        created_at=policy.created_at,
        versions=[
            PolicyVersionResponse.model_validate(version)
            for version in versions
        ],
    )


def create_policy(
    title: str,
    description: str | None,
    original_filename: str,
    source: BinaryIO,
    *,
    submission_key: str | None = None,
) -> PolicyResponse:
    """Create a policy and its first pending document version."""

    title = title.strip()

    if not title or len(title) > 255:
        raise ValueError(
            "Policy title must contain 1–255 characters."
        )

    if description is not None:
        description = description.strip() or None

        if description and len(description) > 5000:
            raise ValueError(
                "Policy description cannot exceed 5000 characters."
            )

    if (
        not original_filename.strip()
        or len(original_filename) > 255
        or "/" in original_filename
        or "\\" in original_filename
        or any(ord(char) < 32 for char in original_filename)
    ):
        raise ValueError("Invalid original filename.")

    # Generate permanent identifiers.
    policy_id = str(uuid4())
    version_id = str(uuid4())

    created_at = int(time.time())

    # Store the original document before creating catalog records.
    stored_document = store_original_document(
        policy_id=policy_id,
        version_id=version_id,
        original_filename=original_filename,
        source=source,
    )

    try:
        # Both database records are created in one transaction.
        with SessionLocal.begin() as session:

            policy = Policy(
                id=policy_id,
                title=title,
                description=description,
                active_version_id=None,
                created_at=created_at,
            )

            session.add(policy)

            # Insert the parent policy before its version.
            session.flush()

            version = PolicyVersion(
                id=version_id,
                policy_id=policy_id,
                version_number=1,
                state=VersionState.PENDING.value,
                original_filename=original_filename,
                storage_path=stored_document.relative_path,
                file_size=stored_document.file_size,
                sha256=stored_document.sha256,
                created_at=created_at,
            )

            session.add(version)
            session.flush()

            # Create a durable processing job for validated uploads.
            if submission_key is not None:
                job = ProcessingJob(
                    id=str(uuid4()),
                    version_id=version_id,
                    submission_key=submission_key,
                    state=JobState.QUEUED.value,
                    attempts=0,
                    error_message=None,
                    created_at=created_at,
                    updated_at=created_at,
                )
                session.add(job)
                session.flush()
            
            result = build_policy_response(
                policy,
                [version],
            )

    except Exception:
        # Clean up the original if the database operation fails.
        remove_staged_document(stored_document)
        raise

    return result


def get_policy(policy_id: str) -> PolicyResponse | None:
    """Retrieve a policy and all its document versions."""

    with SessionLocal() as session:

        policy = session.get(Policy, policy_id)

        if policy is None:
            return None

        versions = list(
            session.scalars(
                select(PolicyVersion)
                .where(
                    PolicyVersion.policy_id == policy_id
                )
                .order_by(
                    PolicyVersion.version_number.desc()
                )
            ).all()
        )

        return build_policy_response(policy, versions)


def list_policies() -> list[PolicyResponse]:
    """Retrieve all policies for the authenticated manager."""

    with SessionLocal() as session:

        policies = session.scalars(
            select(Policy).order_by(
                Policy.created_at.desc(),
                Policy.id,
            )
        ).all()

        versions = session.scalars(
            select(PolicyVersion).order_by(
                PolicyVersion.version_number.desc()
            )
        ).all()

        # Group document versions by their parent policy.
        versions_by_policy = defaultdict(list)

        for version in versions:
            versions_by_policy[version.policy_id].append(
                version
            )

        return [
            build_policy_response(
                policy,
                versions_by_policy[policy.id],
            )
            for policy in policies
        ]


def list_reader_policies() -> list[ReaderPolicyResponse]:
    """Retrieve only active, successfully processed policies."""

    with SessionLocal() as session:

        statement = (
            select(Policy, PolicyVersion)
            .join(
                PolicyVersion,
                (
                    Policy.active_version_id
                    == PolicyVersion.id
                )
                & (
                    Policy.id
                    == PolicyVersion.policy_id
                ),
            )
            .where(
                PolicyVersion.state
                == VersionState.READY.value
            )
            .order_by(Policy.title)
        )

        results = session.execute(statement).all()

        return [
            ReaderPolicyResponse(
                id=policy.id,
                title=policy.title,
                description=policy.description,
                active_version_id=version.id,
                version_number=version.version_number,
            )
            for policy, version in results
        ]