"""Run each test as its own Python process, never against your catalog."""

from contextlib import contextmanager
import os
from pathlib import Path
import secrets
import sys
from tempfile import TemporaryDirectory

from argon2 import PasswordHasher

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

HEAD = {"X-Policy-Request": "1"}
LIB = "/api/management/library/"
PUBLIC = "/api/policies"
MANAGE = "/api/management/policies"


@contextmanager
def fixture():
    if "app.config" in sys.modules:
        raise RuntimeError("Start this script in a fresh Python process.")

    with TemporaryDirectory(prefix="policy-check-") as folder:
        password = secrets.token_urlsafe(24)

        os.environ.update(
            DATA_DIR=folder,
            MANAGER_USERNAME="reviewer",
            MANAGER_PASSWORD_HASH=PasswordHasher().hash(password),
            SESSION_COOKIE_SECURE="false",
        )

        from app.config import DATA_DIR

        if DATA_DIR != Path(folder).resolve():
            raise RuntimeError("Test storage was not isolated.")

        from fastapi.testclient import TestClient
        from app.main import app
        from app.policies.database import engine

        try:
            with TestClient(app) as api:
                assert api.get("/api/health").status_code == 200
                assert api.get(MANAGE).status_code == 401

                login = api.post(
                    "/api/auth/login",
                    headers=HEAD,
                    json={
                        "username": "reviewer",
                        "password": password,
                    },
                )

                assert login.status_code == 200, login.text
                yield api

        finally:
            engine.dispose()


def upload(api):
    from scripts.make_policies import generate, DEST
    from app.policies.worker import process

    generate()

    pdf = (DEST / "02-expenses.pdf").read_bytes()

    reply = api.post(
        MANAGE,
        headers=HEAD,
        data={"title": "Expense Claims"},
        files={"file": ("expense.pdf", pdf, "application/pdf")},
    )

    assert reply.status_code == 202, reply.text

    job = reply.json()["job"]
    process(job["id"])

    return job["policy_id"], job["version_id"]


def path(pid, vid):
    return f"/api/sources/{pid}/{vid}"