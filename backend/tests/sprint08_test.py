from rig import fixture, path, upload, PUBLIC


with fixture() as api:
    from app.policies.catalog import catalog, rows_for
    from app.policies.passages import prepare
    from app.policies.pipeline import setup, check, cycle, publish
    from app.policies.vectors import indexed, store, stage, manifest

    setup()

    pid, vid = upload(api)

    prepare(vid)

    with catalog() as db:
        rows = rows_for(db, vid)

    assert len(rows) > 1

    with store() as client:
        partial = stage(client, pid, vid, rows[:1])

        try:
            publish(vid, partial)

        except ValueError as exc:
            assert "partial" in str(exc)

        else:
            raise AssertionError("Partial version was published.")

        assert api.get(PUBLIC).json() == []
        assert api.get(path(pid, vid)).status_code == 404

        with catalog() as db:
            assert db.execute(
                "SELECT count(*) FROM keywords"
            ).fetchone()[0] == 0

    # Reopen the same on-disk database after the simulated interruption.
    with store() as client:
        cycle(client)
        cycle(client)

        assert indexed(
            client, "version_id", vid
        ) == manifest(pid, vid, rows)

        check(client)

    public = api.get(PUBLIC).json()

    assert len(public) == 1 and public[0]["active_version_id"] == vid

    items = api.get(path(pid, vid)).json()["passages"]

    assert {r["id"] for r in items} == {r["id"] for r in rows}

    with catalog() as db:
        hits = db.execute("""
            SELECT passage_id FROM keywords WHERE keywords MATCH ?
            AND version_id=? ORDER BY bm25(keywords)
        """, ('"45 calendar days"', vid)).fetchall()

        assert len(hits) == 1

    item = next(r for r in items if r["id"] == hits[0][0])

    assert api.get(item["link"]).json()["passages"] == [item]
    assert api.get(item["original"]).status_code == 200


print("SPRINT 08 PASSED")