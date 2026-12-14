"""Run this worker instead of the Sprint 6 extraction loop."""

import argparse
import time
import traceback

from .catalog import (
    candidates,
    catalog,
    install,
    pending,
    rows_for,
)

from .access import locked, IndexBusy
from .passages import prepare
from .vectors import indexed, manifest, stage, store
from .worker import eligible, process
from .withdraw import cleanup


def setup():
    install()

    with catalog(True) as db:
        db.execute("""
            CREATE VIRTUAL TABLE IF NOT EXISTS keywords USING fts5(
                passage_id UNINDEXED,
                version_id UNINDEXED,
                body
            )
        """)


def keywords(db, vid):
    return dict(db.execute(
        "SELECT passage_id, body FROM keywords WHERE version_id=?",
        (vid,)
    ).fetchall())


def publish(vid, receipt):
    with catalog(True) as db:
        ver = pending(db, vid)

        if ver is None:
            return False

        pid = ver["policy_id"]
        rows = rows_for(db, vid)

        if (
            not rows
            or receipt != manifest(pid, vid, rows)
            or any(r["attempt"] != ver["attempt"] for r in rows)
        ):
            raise ValueError(
                "Stale or partial index. Publication stopped."
            )

        old = db.execute(
            "SELECT active_version_id FROM policies WHERE id=?",
            (pid,)
        ).fetchone()[0]

        db.execute(
            "DELETE FROM keywords WHERE version_id=?",
            (vid,)
        )

        db.executemany(
            "INSERT INTO keywords(passage_id,version_id,body) VALUES(?,?,?)",
            [(r["id"], vid, r["body"]) for r in rows],
        )

        if keywords(db, vid) != {
            r["id"]: r["body"] for r in rows
        }:
            raise ValueError("Keyword verification failed.")

        if old:
            db.execute(
                "DELETE FROM keywords WHERE version_id=?",
                (old,)
            )

            db.execute(
                "UPDATE policy_versions SET state='superseded' WHERE id=?",
                (old,),
            )

        db.execute(
            "UPDATE policy_versions SET state='ready' WHERE id=?",
            (vid,)
        )

        db.execute(
            "UPDATE policies SET active_version_id=? WHERE id=?",
            (vid, pid)
        )

        return True


def index_one(client, vid):
    if not prepare(vid):
        return False

    with catalog() as db:
        ver = pending(db, vid)

        if ver is None:
            return False

        rows = rows_for(db, vid)

    receipt = stage(client, ver["policy_id"], vid, rows)

    return publish(vid, receipt)


def cycle(client, retry=False):
    cleanup(client)

    for jid in list(eligible(retry)):
        with catalog() as db:
            allowed = db.execute("""
                SELECT 1 FROM processing_jobs j
                JOIN policy_versions v ON v.id=j.version_id
                LEFT JOIN withdrawals w ON w.policy_id=v.policy_id
                WHERE j.id=? AND w.policy_id IS NULL
                  AND v.version_number=(
                    SELECT MAX(n.version_number)
                    FROM policy_versions n
                    WHERE n.policy_id=v.policy_id
                  )
            """, (jid,)).fetchone()

        if allowed:
            process(jid)

    for vid in candidates():
        if index_one(client, vid):
            print("Published", vid, flush=True)


def check(client):
    with catalog() as db:
        active = db.execute("""
            SELECT p.id, p.active_version_id, p.title
            FROM policies p
            JOIN policy_versions v ON v.id=p.active_version_id
            LEFT JOIN withdrawals w ON w.policy_id=p.id
            WHERE v.policy_id=p.id
              AND v.state='ready'
              AND w.policy_id IS NULL
            ORDER BY p.title
        """).fetchall()

        total = 0

        for pid, vid, title in active:
            rows = rows_for(db, vid)

            if (
                not rows
                or indexed(client, "version_id", vid)
                != manifest(pid, vid, rows)
                or keywords(db, vid)
                != {r["id"]: r["body"] for r in rows}
            ):
                raise ValueError(f"Index mismatch for {title}")

            print(title, len(rows), "passages")

            total += len(rows)

        count = db.execute(
            "SELECT count(*) FROM policies"
        ).fetchone()[0]

        backlog = db.execute(
            "SELECT count(*) FROM withdrawals WHERE cleaned_at IS NULL"
        ).fetchone()[0]

        print(
            f"CHECK: {len(active)} active / {count} policies, "
            f"{total} passages, {backlog} cleanup pending"
        )

        if len(active) != count or backlog:
            raise SystemExit(
                "Check pending uploads, reviews or withdrawals."
            )


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()

    for option in ("--watch", "--retry", "--check"):
        mode.add_argument(option, action="store_true")

    args = parser.parse_args()

    while True:
        try:
            # Do not hold the directory lock while the worker sleeps.
            with locked(), store() as client:
                setup()

                if args.check:
                    return check(client)

                cycle(client, args.retry)

            if not args.watch:
                print("Worker pass finished.")
                return

        except IndexBusy as exc:
            if not args.watch:
                raise SystemExit(str(exc)) from exc

        except Exception:
            if not args.watch:
                raise

            traceback.print_exc()
            time.sleep(10)

        time.sleep(2)


if __name__ == "__main__":
    try:
        main()

    except KeyboardInterrupt:
        print("Worker stopped. Restart to resume.")