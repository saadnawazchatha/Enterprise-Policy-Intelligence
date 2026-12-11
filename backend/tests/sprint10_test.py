from unittest.mock import patch

from rig import fixture, upload, path, PUBLIC, MANAGE, LIB, HEAD


with fixture() as api:
    from app.config import POLICY_FILES_DIR
    from app.policies.catalog import catalog, rows_for, gone
    from app.policies.passages import prepare
    from app.policies.pipeline import cycle, setup, publish, keywords
    from app.policies.vectors import store, stage, indexed
    from app.policies.worker import process
    from scripts.revision_samples import revision

    setup()

    pid, old = upload(api)
    url = LIB + pid

    confirm = {
        "expected": old,
        "confirm": pid
    }

    def remove(body):
        return api.post(
            url + "/withdraw",
            json=body,
            headers=HEAD
        )

    with store() as client:
        cycle(client)

        first = api.get(
            path(pid, old)
        ).json()["passages"][0]

        reply = api.post(
            url + "/replace",
            headers=HEAD,
            data={"expected": old},
            files={"file": ("pending.pdf", revision(30))}
        )

        assert reply.status_code == 202, reply.text

        new = reply.json()["version_id"]

        process(reply.json()["job_id"])

        assert prepare(new)

        with catalog() as db:
            rows = rows_for(db, new)

        late = stage(client, pid, new, rows)

        assert remove({
            **confirm, "confirm": "wrong"
        }).status_code == 422

        assert remove({
            **confirm, "expected": new
        }).status_code == 409

        assert api.get(first["link"]).status_code == 200

        assert remove(confirm).status_code == 200
        assert remove(confirm).status_code == 200

        assert api.get(PUBLIC).json() == []

        for link in (
            first["link"],
            first["original"],
            path(pid, new)
        ):
            assert api.get(link).status_code == 410

        assert api.get(
            LIB + "withdrawing"
        ).json() == [pid]

        assert publish(new, late) is False

        with catalog() as db:
            assert gone(db, pid) and not keywords(db, old)

        # Crash after removing vectors but before deleting the files.
        with patch(
            "app.policies.withdraw.remove_folder",
            side_effect=OSError("simulated interrupted cleanup")
        ):
            try:
                cycle(client)

            except OSError as exc:
                assert "simulated" in str(exc)

            else:
                raise AssertionError(
                    "The interruption did not occur."
                )

        assert (POLICY_FILES_DIR / pid).exists()

        assert api.get(first["link"]).status_code == 410

    with store() as client:
        cycle(client)
        cycle(client)

        assert not indexed(client, "policy_id", pid)

    assert not (POLICY_FILES_DIR / pid).exists()

    assert api.get(MANAGE).json() == []

    assert api.get(LIB + "withdrawing").json() == []

    assert remove(confirm).status_code == 200

    assert publish(new, late) is False

    assert api.get(first["link"]).status_code == 410

    with catalog() as db:
        assert (
            gone(db, pid)
            and not rows_for(db, old)
            and not rows_for(db, new)
        )

        assert not db.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

    api.cookies.clear()

    assert remove(confirm).status_code == 401


print("SPRINT 10 PASSED")