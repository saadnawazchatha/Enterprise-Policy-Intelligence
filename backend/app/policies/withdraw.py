"""Withdraw in one catalog commit. Finish disk cleanup in the worker."""

import shutil
import time
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.auth.routes import require_manager, verify_request_origin
from app.config import DATA_DIR, POLICY_FILES_DIR

from .catalog import catalog, gone
from .edits import existing


router = APIRouter(
    prefix="/api/management/library",
    tags=["Withdrawal"],
    dependencies=[Depends(require_manager)],
)

VERSIONS = "SELECT id FROM policy_versions WHERE policy_id=?"


class Confirmation(BaseModel):
    confirm: str
    expected: str | None


@router.post(
    "/{pid}/withdraw",
    dependencies=[Depends(verify_request_origin)]
)
def withdraw(pid: str, body: Confirmation):
    if body.confirm != pid:
        raise HTTPException(
            422, "Confirmation must match this policy."
        )

    with catalog(True) as db:
        if gone(db, pid):
            return {
                "id": pid,
                "message": "Already withdrawn."
            }

        policy = existing(db, pid)

        if policy["active_version_id"] != body.expected:
            raise HTTPException(
                409, "Refresh before withdrawing."
            )

        now = int(time.time())

        db.execute(
            "INSERT INTO withdrawals(policy_id,removed_at) VALUES (?,?)",
            (pid, now),
        )

        db.execute(
            "UPDATE policies SET active_version_id=NULL WHERE id=?",
            (pid,)
        )

        db.execute(
            f"DELETE FROM keywords WHERE version_id IN ({VERSIONS})",
            (pid,)
        )

        db.execute(f"""
            UPDATE processing_jobs
            SET state='cancelled', updated_at=?
            WHERE version_id IN ({VERSIONS})
              AND state IN ('queued','running')
        """, (now, pid))

    return {
        "id": pid,
        "message": "Withdrawn. Cleanup queued."
    }


@router.get("/withdrawing")
def withdrawing():
    with catalog() as db:
        return [
            r[0] for r in db.execute(
                "SELECT policy_id FROM withdrawals "
                "WHERE cleaned_at IS NULL"
            )
        ]


def remove_folder(pid):
    # Never take a filesystem path from the request.
    root = POLICY_FILES_DIR
    target = root / pid

    if (
        str(UUID(pid)) != pid
        or root.is_symlink()
        or root.is_junction()
        or root.resolve() != DATA_DIR.resolve() / "policies"
        or target.is_symlink()
        or target.is_junction()
        or target.resolve() != root.resolve() / pid
    ):
        raise ValueError(
            "Unexpected policy folder. Inspect storage."
        )

    try:
        shutil.rmtree(target)

    except FileNotFoundError:
        if target.exists():
            raise


def cleanup(client):
    from .vectors import erase, indexed

    for pid in withdrawing():
        erase(client, "policy_id", pid)

        if indexed(client, "policy_id", pid):
            raise RuntimeError(
                "Vector removal incomplete. Retry cleanup."
            )

        remove_folder(pid)

        with catalog(True) as db:
            if not gone(db, pid):
                raise RuntimeError("Missing withdrawal marker.")

            for table in (
                "keywords",
                "passages",
                "readings",
                "processing_jobs"
            ):
                db.execute(
                    f"DELETE FROM {table} "
                    f"WHERE version_id IN ({VERSIONS})",
                    (pid,),
                )

            db.execute(
                "DELETE FROM policy_versions WHERE policy_id=?",
                (pid,)
            )

            db.execute(
                "DELETE FROM policies WHERE id=?",
                (pid,)
            )

            db.execute(
                "UPDATE withdrawals SET cleaned_at=? WHERE policy_id=?",
                (int(time.time()), pid),
            )

        print("Cleaned", pid, flush=True)