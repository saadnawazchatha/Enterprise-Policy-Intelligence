from rig import fixture, upload, LIB, HEAD, MANAGE


with fixture() as api:
    from app.policies.pipeline import setup, cycle
    from app.policies.vectors import store
    from app.policies.passages import prepare
    from app.policies.catalog import catalog, rows_for
    from app.policies.vectors import stage
    from app.policies.worker import process
    from scripts.revision_samples import revision
    from scripts.make_policies import DEST, POLICIES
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
    assert search("FIN-202") == []

    # Use the other five generated PDFs as distractors, including OCR.
    versions = {"FIN-202": old}
    for slug, title, code, *_ in POLICIES:
        if code in versions:
            continue
        pdf = DEST / (slug + ".pdf")
        reply = api.post(
            MANAGE, headers=HEAD, data={"title": title},
            files={"file": (pdf.name, pdf.read_bytes(), "application/pdf")},
        )
        assert reply.status_code == 202, reply.text
        versions[code] = reply.json()["job"]["version_id"]

    with store() as client:
        cycle(client)

    # The identifier must yield the actual rule and exception from its policy.
    for _, _, code, rule_text, exception, *_ in POLICIES:
        exact = search(code)
        assert {h["version_id"] for h in exact} == {versions[code]}, code
        assert any(
            h["keyword"] and code in h["body"].replace(" ", "-")
            for h in exact
        ), code
        assert any(rule_text in h["body"] for h in exact), code
        assert any(exception in h["body"] for h in exact), code
        assert len({h["id"] for h in exact}) == len(exact) <= 14
        assert sum(h["primary"] for h in exact) <= 6

    for query in (
        "fin-202", "FIN 202", "FIN202", "FIN\u2011202", "What is due under FIN-202?"
    ):
        exact = search(query)
        assert {h["version_id"] for h in exact} == {old}, query
        assert any("45 calendar days" in h["body"] for h in exact)
        assert any(h["location"].get("row") == 2 for h in exact)

    assert search("FIN-20") == []
    assert search("FIN-2020") == []
    assert search("What is the deadline under XYZ-999?") == []
    assert any("PKR 25000" in h["body"] for h in search("PKR 25000"))
    assert any("45 calendar days" in h["body"]
               for h in search("Submit expense claims within 45 days"))
    pair = search("Compare FIN-202 and HR-101")
    assert {h["version_id"] for h in pair} == {old, versions["HR-101"]}
    assert any("45 calendar days" in h["body"] for h in pair)
    assert any("20 days of annual leave" in h["body"] for h in pair)
    print("SIX POLICY IDENTIFIERS PASSED")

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

    # The replacement has a different reference. It stays private until ready.
    assert search("LAB-707") == []
    assert {h["version_id"] for h in search("FIN-202")} == {old}
    hits = search("filing deadline")
    assert any(h["version_id"] == old for h in hits)
    assert all(h["version_id"] != new for h in hits)

    # Publish the replacement.
    with store() as client:
        cycle(client)

    hits = search("submit forms within 30 calendar days")

    assert search("FIN-202") == []
    assert {h["version_id"] for h in search("LAB-707")} == {new}
    assert all(h["version_id"] != old for h in hits)

    assert any(
        r["version_id"] == new and "30 calendar days" in r["body"]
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
    assert search("LAB-707") == []
    assert all(h["policy_id"] != pid for h in search("filing deadline"))

    # Verify public access without a manager session.
    api.cookies.clear()

    assert search("LAB-707") == []
    assert {h["version_id"] for h in search("HR-101")} == {versions["HR-101"]}

    # Reject blank questions.
    assert api.post(
        "/api/retrieve",
        json={"question": " "}
    ).status_code == 422


print("SPRINT 11 PASSED")
