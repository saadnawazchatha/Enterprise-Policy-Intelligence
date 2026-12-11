"""Private previews and version-aware reader links."""

import json

from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import FileResponse

from app.auth.routes import require_manager
from .catalog import catalog, gone, rows_for
from .storage import resolve_original_path

router = APIRouter(tags=["Policy evidence"])
private = [Depends(require_manager)]


def version(db, pid, vid, public):
    if gone(db, pid):
        raise HTTPException(410, "Policy withdrawn.")

    row = db.execute("""
        SELECT v.*, p.title, p.description, p.active_version_id
        FROM policy_versions v JOIN policies p ON p.id=v.policy_id
        WHERE p.id=? AND v.id=?
    """, (pid, vid)).fetchone()

    if row is None:
        raise HTTPException(404, "Version unavailable.")

    if public and row["state"] == "superseded":
        raise HTTPException(409, {
            "status": "superseded",
            "current": row["active_version_id"]
        })

    if public and (
        row["active_version_id"] != vid or row["state"] != "ready"
    ):
        raise HTTPException(404, "Version unavailable.")

    return row


def evidence(pid, vid, public, key=None):
    base = "/api/sources" if public else "/api/management/evidence"
    prefix = f"{base}/{pid}/{vid}"

    with catalog() as db:
        v = version(db, pid, vid, public)
        items = []

        for row in rows_for(db, vid):
            if key and row["id"] != key:
                continue

            loc = json.loads(row["location"])
            page = loc.get("page")
            suffix = f"#page={page}" if page else ""

            items.append({
                "id": row["id"],
                "body": row["body"],
                "location": loc,
                "related": json.loads(row["related"]),
                "original": prefix + "/original" + suffix,
                "link": prefix + "/" + row["id"],
            })

        if key and not items:
            raise HTTPException(404, "Unknown passage.")

        return {
            "policy_id": pid,
            "version_id": vid,
            "title": v["title"],
            "description": v["description"],
            "passages": items
        }


def original(pid, vid, public):
    with catalog() as db:
        v = version(db, pid, vid, public)
        path = resolve_original_path(v["storage_path"])

        return FileResponse(
            path,
            filename=v["original_filename"],
            content_disposition_type="inline",
            headers={"Cache-Control": "no-store"},
        )


@router.get(
    "/api/management/evidence/{pid}/{vid}",
    dependencies=private
)
def preview(pid: str, vid: str, response: Response):
    response.headers["Cache-Control"] = "no-store"
    return evidence(pid, vid, False)


@router.get(
    "/api/management/evidence/{pid}/{vid}/original",
    dependencies=private
)
def private_file(pid: str, vid: str):
    return original(pid, vid, False)


@router.get(
    "/api/management/evidence/{pid}/{vid}/{key}",
    dependencies=private
)
def private_item(
    pid: str, vid: str, key: str, response: Response
):
    response.headers["Cache-Control"] = "no-store"
    return evidence(pid, vid, False, key)


@router.get("/api/sources/{pid}/{vid}/original")
def public_file(pid: str, vid: str):
    return original(pid, vid, True)


@router.get("/api/sources/{pid}/{vid}")
@router.get("/api/sources/{pid}/{vid}/{key}")
def source(
    pid: str, vid: str, response: Response,
    key: str | None = None
):
    response.headers["Cache-Control"] = "no-store"
    return evidence(pid, vid, True, key)