from rig import fixture, path, upload, PUBLIC


with fixture() as api:
    from app.policies.passages import prepare, pieces, LIMIT
    from app.policies.catalog import catalog, rows_for
    from app.policies.storage import resolve_original_path

    pid, vid = upload(api)

    assert api.get(PUBLIC).json() == []
    assert api.get(path(pid, vid)).status_code == 404

    first = prepare(vid)

    assert first and first == prepare(vid)

    with catalog() as db:
        assert len(rows_for(db, vid)) == len(first)

        name = db.execute(
            "SELECT storage_path FROM policy_versions WHERE id=?",
            (vid,)
        ).fetchone()[0]

    # A leftover file from another attempt must never be selected.
    resolve_original_path(name).with_name(
        "layout-99.json"
    ).write_text("{}")

    assert prepare(vid) == first

    preview = f"/api/management/evidence/{pid}/{vid}"
    info = api.get(preview).json()
    rows = info["passages"]

    rule = next(r for r in rows if "45 calendar" in r["body"])
    note = next(r for r in rows if "extension" in r["body"])

    assert note["id"] in rule["related"]
    assert rule["id"] in note["related"]

    loc = rule["location"]

    assert loc["page"] == 1 and "Standard rule" in loc["heading"]

    row = next(r for r in rows if "Filing period" in r["body"])
    loc = row["location"]

    assert loc["row"] == 2 and loc["table"] == 1

    assert dict(
        zip(loc["headers"], loc["cells"])
    )["Standard"] == "45 days"

    assert api.get(row["link"]).json()["passages"] == [row]
    assert api.get(rule["original"]).content.startswith(b"%PDF")

    parts = list(pieces("clause " * 200))

    assert len(parts) > 1 and all(
        len(p[2]) <= LIMIT for p in parts
    )

    assert all(
        a[1] > b[0] for a, b in zip(parts, parts[1:])
    )

    assert api.get(PUBLIC).json() == []

    api.cookies.clear()

    assert api.get(preview).status_code == 401


print("SPRINT 07 PASSED")