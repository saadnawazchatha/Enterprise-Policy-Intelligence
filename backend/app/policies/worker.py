"""Single Windows worker for the Sprint 4 processing queue."""

import argparse
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import time
import traceback

from sqlalchemy import select
from app.config import DATA_DIR
from . import scan
from .database import SessionLocal, initialize_policy_database
from .models import Policy, PolicyVersion, ProcessingJob
from .readers import extract
from .results import Reading, layout_path, records
from .storage import resolve_original_path


def eligible(retry):
    with SessionLocal() as db:
        query = records().order_by(ProcessingJob.created_at)
        for job, version, policy, reading in db.execute(query).all():
            if policy.active_version_id == version.id:
                continue
            if version.state not in {"pending", "processing", "failed"}:
                continue
            ext = Path(version.storage_path).suffix.lower()
            if not scan.ENABLED and ext not in {".pdf", ".docx"}:
                continue
            review = reading is not None and reading.state == "review"
            if job.state in {"queued", "running"} or (
                retry and (job.state == "failed" or review)
            ):
                yield job.id


def save_layout(target, data):
    temp = target.with_suffix(".tmp")
    try:
        with temp.open("w", encoding="utf-8") as out:
            json.dump(data, out, ensure_ascii=False, indent=2)
            out.flush()
            os.fsync(out.fileno())
        os.replace(temp, target)
    finally:
        temp.unlink(missing_ok=True)


def process(job_id):
    with SessionLocal.begin() as db:
        job = db.get(ProcessingJob, job_id)
        version = db.get(PolicyVersion, job.version_id)
        policy = db.get(Policy, version.policy_id)
        if policy.active_version_id == version.id:
            return
        job.state = "running"
        job.attempts += 1
        job.error_message = None
        version.state = "processing"
        attempt = job.attempts
        db.flush()

    try:
        source = resolve_original_path(version.storage_path)
        with source.open("rb") as stream:
            checksum = hashlib.file_digest(stream, "sha256").hexdigest()
        if checksum != version.sha256:
            raise ValueError("Original file checksum mismatch.")
        data = extract(source)
        state = "review" if data["issues"] else "extracted"
        data.update(
            state=state, attempt=attempt, policy_id=version.policy_id,
            version_id=version.id, sha256=checksum,
            filename=version.original_filename,
        )
        save_layout(layout_path(version, attempt), data)
        with SessionLocal.begin() as db:
            current = db.get(ProcessingJob, job_id)
            doc = db.get(PolicyVersion, version.id)
            db.merge(Reading(
                version_id=version.id, attempt=attempt, state=state,
                block_count=len(data["blocks"]), issues=data["issues"],
            ))
            current.state = "succeeded"
            doc.state = "pending"
        print(job_id, state, len(data["blocks"]), "blocks", flush=True)
    except Exception as exc:
        with SessionLocal.begin() as db:
            current = db.get(ProcessingJob, job_id)
            current.state = "failed"
            current.error_message = f"{type(exc).__name__}: {exc}"[:500]
            db.get(PolicyVersion, version.id).state = "failed"
        print(job_id, "failed", flush=True)
        traceback.print_exc()


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--watch", action="store_true")
    mode.add_argument("--retry", action="store_true")
    args = parser.parse_args()
    DATA_DIR.mkdir(exist_ok=True, parents=True)
    with (DATA_DIR / "reader.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            raise SystemExit("A worker is already running for this folder.")
        initialize_policy_database()
        while True:
            jobs = list(eligible(args.retry))
            for job_id in jobs:
                process(job_id)
            if not args.watch:
                print(f"Worker pass finished. Selected {len(jobs)} job(s).")
                return
            time.sleep(2)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Worker stopped. The next pass resumes unfinished jobs.")