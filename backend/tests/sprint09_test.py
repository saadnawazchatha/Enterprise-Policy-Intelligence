from contextlib import redirect_stderr
from io import StringIO
from unittest.mock import patch

from rig import fixture, upload, path, HEAD, LIB, PUBLIC, MANAGE


with fixture() as api:
    from app.policies.pipeline import cycle, setup, check, keywords
    from app.policies.catalog import catalog
    from app.policies.vectors import store
    from scripts.revision_samples import revision

    setup()

    pid, old = upload(api)
    url = LIB + pid

    def submit(days):
        return api.post(
            url + "/replace",
            headers=HEAD,
            data={"expected": old},
            files={
                "file": (
                    "revision.pdf",
                    revision(days),
                    "application/pdf"
                )
            },
        )

    with store() as client:
        cycle(client)

        patch_data = {
            "title": "Filing rules",
            "description": "New owner"
        }

        assert api.post(
            url + "/details",
            json=patch_data
        ).status_code == 403

        result = api.post(
            url + "/details",
            json=patch_data,
            headers=HEAD
        )

        assert result.status_code == 200, result.text

        current = api.get(PUBLIC).json()[0]

        assert current["id"] == pid
        assert current["title"] == "Filing rules"
        assert current["description"] == "New owner"
        assert current["active_version_id"] == old

        reply = submit(31)

        assert reply.status_code == 202, reply.text
        assert submit(32).status_code == 409

        with patch(
            "app.policies.worker.extract",
            side_effect=ValueError("Intentional failed revision")
        ), redirect_stderr(StringIO()):
            cycle(client)

        assert api.get(path(pid, old)).status_code == 200
        assert api.get(PUBLIC).json()[0]["active_version_id"] == old

        assert api.get(
            path(pid, reply.json()["version_id"])
        ).status_code == 404

        replacement = submit(30)

        assert replacement.status_code == 202, replacement.text

        new = replacement.json()["version_id"]

        assert api.get(path(pid, new)).status_code == 404
        assert api.get(path(pid, old)).status_code == 200

        cycle(client)
        check(client)

        assert submit(32).status_code == 409

        assert api.get(path(pid, old)).status_code == 409

        assert api.get(
            path(pid, old) + "/original"
        ).status_code == 409

        assert "30 calendar days" in api.get(path(pid, new)).text

        assert api.get(PUBLIC).json()[0]["active_version_id"] == new

        policies = api.get(MANAGE).json()

        assert len(policies) == 1 and policies[0]["id"] == pid

        states = {
            v["id"]: v["state"]
            for v in policies[0]["versions"]
        }

        assert states[old] == "superseded" and states[new] == "ready"

        assert states[reply.json()["version_id"]] == "failed"

        with catalog() as db:
            assert not keywords(db, old) and keywords(db, new)


print("SPRINT 09 PASSED")