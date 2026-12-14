from rig import fixture, upload, LIB, HEAD


with fixture() as api:
    from app.policies.pipeline import setup, cycle
    from app.policies.vectors import store
    from app.policies.passages import prepare
    from app.policies.catalog import catalog, rows_for
    from app.policies.vectors import stage
    from app.policies.worker import process
    from scripts.revision_samples import revision
    from app.qa.retrieval import fuse, expression

    setup()

    pid, old = upload(api)

    def search(q):
        reply = api.post(
            "/api/retrieve",
            json={"question": q}
        )

        assert reply.status_code == 200, reply.text

        return reply.json()["evidence"]

    # Pending policies must not appear in search results.
    assert search("expense claims") == []

    with store() as client:
        cycle(client)

    # Verify exact keyword retrieval.
    exact = search("FIN-202")

    assert any(
        "FIN-202" in r["body"] and r["keyword"]
        for r in exact
    )

    # Verify semantic retrieval using a paraphrased question.
    hits = search(
        "How soon after a purchase can I request "
        "reimbursement for an expense?"
    )

    rule = next(
        r for r in hits
        if "45 calendar days" in r["body"]
    )

    assert rule["semantic"], hits

    assert any(
        "extension" in r["body"]
        for r in hits
    )

    # Verify source accessibility.
    assert api.get(rule["link"]).status_code == 200

    # Verify safe keyword expression construction.
    assert expression('" OR * NEAR (') == '"near"'

    search('" OR * NEAR (')

    # Verify reciprocal rank fusion.
    assert fuse(["a", "b"], ["b", "c"])[0] == "b"

    # Stage a replacement without publishing it.
    # Its vector must not leak.
    reply = api.post(
        LIB + pid + "/replace",
        headers=HEAD,
        data={"expected": old},
        files={"file": ("new.pdf", revision(30))}
    )

    assert reply.status_code == 202, reply.text

    new = reply.json()["version_id"]

    process(reply.json()["job_id"])

    assert prepare(new)

    with catalog() as db:
        rows = rows_for(db, new)

    with store() as client:
        stage(client, pid, new, rows)

    # Only the original active version is searchable.
    assert all(
        r["version_id"] == old
        for r in search("filing deadline")
    )

    # Publish the replacement.
    with store() as client:
        cycle(client)

    hits = search("submit forms within 30 calendar days")

    assert hits and all(
        r["version_id"] == new
        for r in hits
    )

    assert any(
        "30 calendar days" in r["body"]
        for r in hits
    )

    # Withdraw the policy.
    assert api.post(
        LIB + pid + "/withdraw",
        headers=HEAD,
        json={
            "confirm": pid,
            "expected": new
        }
    ).status_code == 200

    # Withdrawn evidence must disappear before physical cleanup.
    assert search("filing deadline") == []

    # Verify public access without a manager session.
    api.cookies.clear()

    assert search("filing deadline") == []

    # Reject blank questions.
    assert api.post(
        "/api/retrieve",
        json={"question": " "}
    ).status_code == 422


print("SPRINT 11 PASSED")