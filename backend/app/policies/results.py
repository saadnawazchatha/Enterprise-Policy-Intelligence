"""Private reading results for the existing policy manager."""

import json
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import ForeignKey, JSON, select
from sqlalchemy.orm import Mapped, mapped_column

from app.auth.routes import require_manager
from .database import Base, SessionLocal
from .models import Policy, PolicyVersion, ProcessingJob
from .storage import resolve_original_path


class Reading(Base):
    __tablename__ = "readings"

    version_id: Mapped[str] = mapped_column(
        ForeignKey("policy_versions.id"), primary_key=True
    )
    attempt: Mapped[int]
    state: Mapped[str]
    block_count: Mapped[int]
    issues: Mapped[list[str]] = mapped_column(JSON)


def layout_path(version, attempt):
    original = resolve_original_path(version.storage_path)
    return original.with_name(f"layout-{attempt}.json")


router = APIRouter(
    prefix="/api/management/extractions",
    tags=["Document reading"],
    dependencies=[Depends(require_manager)],
)


def records():
    return (
        select(ProcessingJob, PolicyVersion, Policy, Reading)
        .select_from(ProcessingJob)
        .join(PolicyVersion, ProcessingJob.version_id == PolicyVersion.id)
        .join(Policy, Policy.id == PolicyVersion.policy_id)
        .outerjoin(Reading, Reading.version_id == PolicyVersion.id)
    )


@router.get("")
def summaries(response: Response):
    response.headers["Cache-Control"] = "no-store"
    result = []
    with SessionLocal() as db:
        query = records().order_by(ProcessingJob.created_at.desc())
        for job, version, policy, reading in db.execute(query):
            current = (
                job.state == "succeeded" and reading is not None
                and reading.attempt == job.attempts
            )
            issues = [job.error_message] if job.error_message else []
            result.append({
                "title": policy.title, "filename": version.original_filename,
                "policy_id": policy.id, "version_id": version.id,
                "job_id": job.id, "attempts": job.attempts,
                "state": reading.state if current else job.state,
                "blocks": reading.block_count if current else 0,
                "issues": reading.issues if current else issues,
            })
    return result


@router.get("/{version_id}")
def detail(version_id: str, response: Response):
    response.headers["Cache-Control"] = "no-store"
    with SessionLocal() as db:
        query = records().where(PolicyVersion.id == version_id)
        row = db.execute(query).one_or_none()
        if row is None:
            raise HTTPException(404, "Unknown upload version.")
        job, version, policy, reading = row
        if (job.state != "succeeded" or reading is None
                or reading.attempt != job.attempts):
            raise HTTPException(409, "No current layout. Refresh the list.")
        try:
            path = layout_path(version, job.attempts)
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise HTTPException(409, "Layout unavailable. Check storage.") from exc
        if (data.get("version_id") != version.id
                or data.get("policy_id") != policy.id
                or data.get("sha256") != version.sha256
                or data.get("attempt") != job.attempts):
            raise HTTPException(409, "Layout identity mismatch.")
        return data