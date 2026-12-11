"""Manager corrections and replacement uploads under one policy ID."""

from hashlib import sha256
import time
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from python_multipart.exceptions import MultipartParseError
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import UploadFile

from app.auth.routes import require_manager, verify_request_origin
from app.config import MAX_UPLOAD_REQUEST_BYTES
from .catalog import catalog, gone
from .storage import remove_staged_document, store_original_document
from .validation import UploadValidationError, validate_document


router = APIRouter(
    prefix="/api/management/library",
    tags=["Policy updates"],
    dependencies=[
        Depends(require_manager),
        Depends(verify_request_origin),
    ],
)


class Details(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    description: str = Field(default="", max_length=5000)


def existing(db, pid):
    if gone(db, pid):
        raise HTTPException(410, "Policy withdrawn.")

    row = db.execute(
        "SELECT * FROM policies WHERE id=?",
        (pid,)
    ).fetchone()

    if row is None:
        raise HTTPException(404, "Unknown policy.")

    return row


@router.post("/{pid}/details")
def edit(pid: str, change: Details):
    if not change.title.strip():
        raise HTTPException(422, "Enter a title.")

    with catalog(True) as db:
        existing(db, pid)

        db.execute(
            "UPDATE policies SET title=?, description=? WHERE id=?",
            (
                change.title.strip(),
                change.description.strip() or None,
                pid
            ),
        )

    return {"id": pid, "message": "Details saved."}


def enqueue(pid, expected, filename, stream):
    try:
        info = validate_document(filename, stream)

    except UploadValidationError as exc:
        raise HTTPException(exc.status_code, str(exc)) from exc

    saved = None

    try:
        with catalog(True) as db:
            policy = existing(db, pid)

            if not expected or policy["active_version_id"] != expected:
                raise HTTPException(409, "Refresh the active version.")

            latest = db.execute("""
                SELECT v.*, r.state AS reading FROM policy_versions v
                LEFT JOIN readings r ON r.version_id=v.id
                WHERE v.policy_id=?
                ORDER BY v.version_number DESC LIMIT 1
            """, (pid,)).fetchone()

            if (
                latest["id"] != expected
                and latest["state"] != "failed"
                and latest["reading"] != "review"
            ):
                raise HTTPException(
                    409, "A replacement is already pending."
                )

            old = db.execute(
                "SELECT sha256 FROM policy_versions WHERE id=?",
                (expected,)
            ).fetchone()

            if info.sha256 == old[0]:
                raise HTTPException(409, "That file is already active.")

            number = latest["version_number"] + 1

            vid, jid = str(uuid4()), str(uuid4())

            key = sha256(
                f"{pid}:{number}:{info.sha256}".encode()
            ).hexdigest()

            saved = store_original_document(
                pid, vid, info.filename, stream
            )

            if saved.sha256 != info.sha256:
                raise ValueError("File changed during upload.")

            now = int(time.time())

            db.execute("""
                INSERT INTO policy_versions(
                    id,policy_id,version_number,state,original_filename,
                    storage_path,file_size,sha256,created_at
                ) VALUES (?,?,?,'pending',?,?,?,?,?)
            """, (
                vid, pid, number, info.filename, saved.relative_path,
                saved.file_size, saved.sha256, now
            ))

            db.execute("""
                INSERT INTO processing_jobs(
                    id,version_id,submission_key,state,attempts,
                    created_at,updated_at
                ) VALUES (?,?,?,'queued',0,?,?)
            """, (jid, vid, key, now, now))

    except Exception:
        if saved:
            remove_staged_document(saved)
        raise

    return {
        "policy_id": pid,
        "version_id": vid,
        "job_id": jid,
        "version_number": number,
        "message": "Replacement queued.",
    }


@router.post("/{pid}/replace", status_code=202)
async def replace(pid: str, request: Request):
    kind = request.headers.get(
        "content-type", ""
    ).split(";")[0].lower()

    if kind.strip() != "multipart/form-data":
        raise HTTPException(415, "Use a multipart upload.")

    length = request.headers.get("content-length", "")

    if (
        request.headers.get("transfer-encoding")
        or not length.isdecimal()
    ):
        raise HTTPException(411, "A known upload size is required.")

    if not 0 < int(length) <= MAX_UPLOAD_REQUEST_BYTES:
        raise HTTPException(413, "Check the upload size.")

    try:
        async with request.form(
            max_files=1,
            max_fields=1,
            max_part_size=1024
        ) as form:
            file, expected = form.get("file"), form.get("expected")

            if (
                not isinstance(file, UploadFile)
                or not file.filename
                or not isinstance(expected, str)
            ):
                raise HTTPException(
                    422, "Supply file and expected version."
                )

            return await run_in_threadpool(
                enqueue, pid, expected, file.filename, file.file
            )

    except MultipartParseError as exc:
        raise HTTPException(400, "Invalid upload form.") from exc