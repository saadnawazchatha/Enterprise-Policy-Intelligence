"""Rank active passages only; resolve all text against the SQLite catalog."""

from dataclasses import dataclass
from hashlib import sha256
import json
import re

from qdrant_client import models

from app.policies.access import locked
from app.policies.catalog import catalog
from app.policies.vectors import NAME, encoder, store


POOL = 24
PRIMARY = 6
MAX_HITS = 14

MIN_SIM = 0.55  # Initial threshold; tune on reference questions.

STOP = set("""
a an the is are was were be been to of in on at for from by
and or it its this that my your our i we me you they their what which who
when where why how can could may do does did must should would have has
had please tell about policy policies company employee employees staff
""".split())


ACTIVE = """
    FROM policies p
    JOIN policy_versions v ON v.id=p.active_version_id
    LEFT JOIN withdrawals w ON w.policy_id=p.id
    WHERE v.policy_id=p.id
      AND v.state='ready'
      AND w.policy_id IS NULL
"""


class LibraryChanged(RuntimeError):
    pass


@dataclass
class Result:
    stamp: tuple
    hits: list[dict]


def terms(text):
    words = re.findall(r"[a-z0-9]+", text.casefold())

    return list(
        dict.fromkeys(w for w in words if w not in STOP)
    )[:24]


def expression(question):
    # FTS operators and punctuation from the question never become syntax.
    words = terms(question)

    clauses = ['"' + word + '"' for word in words]

    if 1 < len(words) <= 8:
        clauses.insert(0, '"' + ' '.join(words) + '"')

    return " OR ".join(clauses)


def snapshot(db):
    return tuple(
        tuple(r) for r in db.execute(
            "SELECT p.id, v.id, p.title, p.description " +
            ACTIVE +
            " ORDER BY p.id"
        )
    )


def active_rows(db):
    records = db.execute("""
        SELECT s.*, p.id AS policy_id, p.title, v.version_number
        FROM passages s
        JOIN policy_versions v ON v.id=s.version_id
        JOIN policies p
          ON p.active_version_id=v.id AND v.policy_id=p.id
        LEFT JOIN withdrawals w ON w.policy_id=p.id
        WHERE v.state='ready' AND w.policy_id IS NULL
        ORDER BY s.id
    """)

    result = {}

    for row in records:
        loc = json.loads(row["location"])

        base = (
            f'/api/sources/{row["policy_id"]}/'
            f'{row["version_id"]}'
        )

        result[row["id"]] = {
            "id": row["id"],
            "policy_id": row["policy_id"],
            "version_id": row["version_id"],
            "title": row["title"],
            "version_number": row["version_number"],
            "attempt": row["attempt"],
            "body": row["body"],
            "location": loc,
            "related": json.loads(row["related"]),
            "link": base + "/" + row["id"],
            "original": base + "/original" + (
                f'#page={loc["page"]}' if loc.get("page") else ""
            ),
        }

    return result


def keyword_rank(db, question):
    match = expression(question)

    if not match:
        return []

    return [r[0] for r in db.execute("""
        SELECT k.passage_id FROM keywords k
        JOIN passages s
          ON s.id=k.passage_id AND s.version_id=k.version_id
        JOIN policy_versions v ON v.id=s.version_id
        JOIN policies p
          ON p.active_version_id=v.id AND v.policy_id=p.id
        LEFT JOIN withdrawals w ON w.policy_id=p.id
        WHERE keywords MATCH ?
          AND v.state='ready'
          AND w.policy_id IS NULL
          AND k.body=s.body
        ORDER BY bm25(keywords), k.passage_id
        LIMIT ?
    """, (match, POOL))]


def dense_rank(client, question, rows):
    versions = sorted({
        r["version_id"] for r in rows.values()
    })

    if not versions:
        return []

    vector = next(
        iter(encoder().query_embed(question))
    ).tolist()

    response = client.query_points(
        collection_name=NAME,
        query=vector,
        limit=POOL,
        score_threshold=MIN_SIM,
        with_payload=True,
        query_filter=models.Filter(
            must=[
                models.FieldCondition(
                    key="version_id",
                    match=models.MatchAny(any=versions)
                )
            ]
        ),
    )

    result = []

    for hit in response.points:
        row = rows.get(str(hit.id))

        if row is None:
            continue

        expected = {
            k: row[k]
            for k in ("policy_id", "version_id", "attempt")
        }

        expected.update(
            passage_id=row["id"],
            digest=sha256(row["body"].encode()).hexdigest()
        )

        if hit.payload == expected:
            result.append(row["id"])

    return result


def fuse(keyword, dense):
    scores = {}

    for ranking in (keyword, dense):
        for rank, key in enumerate(dict.fromkeys(ranking), 1):
            scores[key] = scores.get(key, 0) + 1 / (60 + rank)

    return sorted(
        scores,
        key=lambda k: (-scores[k], k)
    )


def select(rows, keyword, dense):
    keys = [
        k for k in fuse(keyword, dense) if k in rows
    ][:PRIMARY]

    hits = [
        dict(
            rows[k],
            primary=True,
            keyword=k in keyword,
            semantic=k in dense
        )
        for k in keys
    ]

    seen = set(keys)

    for hit in list(hits):
        for key in hit["related"]:
            if len(hits) >= MAX_HITS:
                break

            row = rows.get(key)

            if (
                row
                and key not in seen
                and row["version_id"] == hit["version_id"]
            ):
                hits.append(
                    dict(
                        row,
                        primary=False,
                        keyword=False,
                        semantic=False
                    )
                )

                seen.add(key)

    return hits


def ensure_current(result):
    with catalog() as db:
        if snapshot(db) != result.stamp:
            raise LibraryChanged(
                "Policies changed. Ask again."
            )

        rows = active_rows(db)

        for hit in result.hits:
            current = rows.get(hit["id"])

            if not current or any(
                hit[k] != v for k, v in current.items()
            ):
                raise LibraryChanged(
                    "Evidence changed. Ask again."
                )


def retrieve(question):
    # Keep the same Qdrant owner lock until the client has closed.
    with locked(), store() as client:
        with catalog() as db:
            stamp = snapshot(db)
            rows = active_rows(db)
            keyword = keyword_rank(db, question)

        dense = dense_rank(client, question, rows)

        result = Result(
            stamp,
            select(rows, keyword, dense)
        )

        ensure_current(result)

    return result