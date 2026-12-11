"""Build deterministic passages from the current successful attempt."""

import hashlib
import json
import re
from uuid import UUID, uuid5

from .catalog import candidates, catalog, exclusive, install, pending
from .storage import resolve_original_path

LIMIT = 360
OVERLAP = 42

EXCEPTION = re.compile(
    r"\b(exceptions?|unless|except|extension|exempt|however)\b", re.I
)


def pieces(text):
    start = 0
    while start < len(text):
        end = min(start + LIMIT, len(text))
        if end < len(text):
            split = text.rfind(" ", start + LIMIT // 2, end)
            if split > start:
                end = split
        yield start, end, text[start:end]
        if end == len(text):
            break
        start = end - OVERLAP


def units(block):
    loc = {
        k: v for k, v in block.items()
        if k not in {"text", "rows"}
    }
    if block["kind"] == "table":
        for row in block["rows"]:
            pairs = zip(block["headers"], row["cells"], strict=True)
            text = " | ".join(f"{h}: {value}" for h, value in pairs)
            yield text, {**loc, **row}
    elif block["kind"] != "heading" and block["text"].strip():
        yield block["text"], loc


def split_layout(layout):
    vid = layout["version_id"]
    items = []

    # Each unit keeps a pointer to its source, including the table row.
    for block in layout["blocks"]:
        for text, loc in units(block):
            for start, end, body in pieces(text):
                anchor = {**loc, "start": start, "end": end}
                key = json.dumps(
                    [layout["attempt"], anchor, body], sort_keys=True
                )
                items.append({
                    "id": str(uuid5(UUID(vid), key)),
                    "body": body,
                    "location": anchor,
                    "related": [],
                })

    if not items:
        raise ValueError("No usable passages. Inspect the source layout.")

    # Link split parts and nearby exceptions in both directions.
    for i, item in enumerate(items):
        loc = item["location"]
        heading = loc.get("heading", [])
        flagged = EXCEPTION.search(" ".join(heading + [item["body"]]))

        for other in reversed(items[max(0, i - 12):i]):
            before = other["location"]
            same = (
                loc["order"] == before["order"]
                and loc.get("row") == before.get("row")
            )

            if same:
                if other is not items[i - 1]:
                    continue
            elif not flagged:
                break
            elif loc["order"] - before["order"] > 6:
                break
            elif (
                heading and before.get("heading")
                and heading[0] != before["heading"][0]
                and not EXCEPTION.search(heading[0])
            ):
                continue

            item["related"].append(other["id"])
            other["related"].append(item["id"])

    return items


def prepare(vid):
    with catalog() as db:
        ver = pending(db, vid)

    if ver is None:
        return []

    source = resolve_original_path(ver["storage_path"])

    with source.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()

    attempt = ver["attempt"]
    path = source.with_name(f"layout-{attempt}.json")
    data = json.loads(path.read_text(encoding="utf-8"))

    if (
        digest != ver["sha256"]
        or data["sha256"] != digest
        or data["policy_id"] != ver["policy_id"]
        or data["version_id"] != vid
        or data["attempt"] != attempt
        or data["state"] != "extracted"
        or data["issues"]
        or len(data["blocks"]) != ver["block_count"]
    ):
        raise ValueError("Source and approved layout do not match.")

    items = split_layout(data)

    with catalog(True) as db:
        latest = pending(db, vid)

        if latest is None or latest["attempt"] != attempt:
            return []

        db.execute("DELETE FROM passages WHERE version_id=?", (vid,))

        db.executemany("""
            INSERT INTO passages
            (id, version_id, attempt, seq, body, location, related)
            VALUES (?,?,?,?,?,?,?)
        """, [
            (
                item["id"], vid, attempt, n, item["body"],
                json.dumps(item["location"]),
                json.dumps(item["related"])
            )
            for n, item in enumerate(items, 1)
        ])

    return items


if __name__ == "__main__":
    with exclusive():
        install()
        for version in candidates():
            print(version, len(prepare(version)), "passages")