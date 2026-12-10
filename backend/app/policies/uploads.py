import hashlib
import json

from typing import BinaryIO

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.policies.database import SessionLocal

from app.policies.models import (
    ProcessingJob,
    PolicyVersion,
)

from app.policies.schemas import (
    ProcessingJobResponse,
    PolicyUploadResponse,
)

from app.policies.service import create_policy

from app.policies.validation import (
    UploadValidationError,
    validate_document,
)


def build_submission_key(
    title: str,
    description: str | None,
    checksum: str,
) -> str:
    """Generate a deterministic fingerprint for a submission."""

    submission = json.dumps(
        {
            "title": title,
            "description": description,
            "sha256": checksum,
        },
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
    )

    return hashlib.sha256(
        submission.encode("utf-8")
    ).hexdigest()


def build_job_response(
    job: ProcessingJob,
    version: PolicyVersion,
) -> ProcessingJobResponse:
    """Convert database records into job metadata."""

    return ProcessingJobResponse(
        id=job.id,
        policy_id=version.policy_id,
        version_id=version.id,
        state=job.state,
        version_state=version.state,
        attempts=job.attempts,
        error_message=job.error_message,
        created_at=job.created_at,
        updated_at=job.updated_at,
    )


def get_processing_job(
    job_id: str,
) -> ProcessingJobResponse | None:
    """Retrieve a processing job using its unique ID."""

    with SessionLocal() as session:

        statement = (
            select(ProcessingJob, PolicyVersion)
            .join(
                PolicyVersion,
                ProcessingJob.version_id == PolicyVersion.id,
            )
            .where(ProcessingJob.id == job_id)
        )

        result = session.execute(statement).one_or_none()

        if result is None:
            return None

        job, version = result

        return build_job_response(job, version)


def find_existing_submission(
    submission_key: str,
) -> ProcessingJobResponse | None:
    """Find an earlier submission using its fingerprint."""

    with SessionLocal() as session:

        statement = (
            select(ProcessingJob, PolicyVersion)
            .join(
                PolicyVersion,
                ProcessingJob.version_id == PolicyVersion.id,
            )
            .where(
                ProcessingJob.submission_key == submission_key
            )
        )

        result = session.execute(statement).one_or_none()

        if result is None:
            return None

        job, version = result

        return build_job_response(job, version)


def duplicate_response(
    job: ProcessingJobResponse,
) -> PolicyUploadResponse:
    """Return the original job for a repeated submission."""

    return PolicyUploadResponse(
        message="This policy submission already exists.",
        duplicate=True,
        job=job,
    )


def submit_policy_upload(
    title: str,
    description: str | None,
    filename: str,
    source: BinaryIO,
) -> PolicyUploadResponse:
    """Validate and persist a new policy submission."""

    # Normalize metadata before validation and fingerprinting.
    title = title.strip()

    if not title or len(title) > 255:
        raise UploadValidationError(
            "Policy title must contain 1–255 characters."
        )

    if description is not None:
        description = description.strip() or None

        if description and len(description) > 5000:
            raise UploadValidationError(
                "Policy description cannot exceed 5000 characters."
            )

    # Validate the actual document before storing it.
    document = validate_document(
        filename=filename,
        source=source,
    )

    # Create a fingerprint from metadata and document contents.
    submission_key = build_submission_key(
        title=title,
        description=description,
        checksum=document.sha256,
    )

    # Return an existing job when the submission is repeated.
    existing_job = find_existing_submission(submission_key)

    if existing_job is not None:
        return duplicate_response(existing_job)

    try:
        # Create the policy, version and job in one transaction.
        create_policy(
            title=title,
            description=description,
            original_filename=document.filename,
            source=source,
            submission_key=submission_key,
        )

    except IntegrityError:
        # Handle concurrent identical submissions safely.
        existing_job = find_existing_submission(submission_key)

        if existing_job is not None:
            return duplicate_response(existing_job)

        # Propagate unrelated database integrity errors.
        raise

    job = find_existing_submission(submission_key)

    if job is None:
        raise RuntimeError(
            "Processing job was not found after upload."
        )

    return PolicyUploadResponse(
        message="Policy uploaded and queued for processing.",
        duplicate=False,
        job=job,
    )