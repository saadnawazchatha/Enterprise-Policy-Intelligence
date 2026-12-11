"""Run as a script from backend. All database writes use a temporary folder."""

from contextlib import contextmanager
from http.cookiejar import CookieJar
from io import BytesIO
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread
import time
from urllib.error import HTTPError
from urllib.request import HTTPCookieProcessor, Request, build_opener

from argon2 import PasswordHasher
from docx import Document
from reportlab.pdfgen import canvas
import uvicorn

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))
BASE = "/api/management/extractions"
UPLOAD = "/api/management/policies"


def check(label, ok):
    if not ok:
        raise AssertionError(label)
    print("PASS", label)


class Lab:
    def __init__(self, port, folder):
        self.url = f"http://127.0.0.1:{port}"
        self.folder = Path(folder)
        self.client = build_opener(HTTPCookieProcessor(CookieJar()))

    def api(self, path, body=None, content_type="application/json", want=200):
        headers = {"Content-Type": content_type, "X-Policy-Request": "1"}
        req = Request(self.url + path, data=body, headers=headers)
        try:
            with self.client.open(req, timeout=30) as res:
                status, result = res.status, json.load(res)
        except HTTPError as err:
            status, result = err.code, err.read().decode()
        if status != want:
            raise AssertionError(f"{path} expected {want}, got {status}: {result}")
        return result

    def upload(self, title, name, content, want=202):
        boundary = secrets.token_hex(12)
        start = (
            f'--{boundary}\r\nContent-Disposition: form-data; name="title"'
            f'\r\n\r\n{title}\r\n--{boundary}\r\n'
            'Content-Disposition: form-data; name="file"; '
            f'filename="{name}"\r\nContent-Type: application/octet-stream'
            '\r\n\r\n'
        )
        data = start.encode() + content + f"\r\n--{boundary}--\r\n".encode()
        kind = "multipart/form-data; boundary=" + boundary
        return self.api(UPLOAD, data, kind, want)["job"]

    def worker(self, *args):
        subprocess.run(
            [sys.executable, "-m", "app.policies.worker", *args],
            cwd=BACKEND, check=True, timeout=240,
        )

    def layout(self, job):
        return self.api(BASE + "/" + job["version_id"])


@contextmanager
def isolated_api():
    with TemporaryDirectory(prefix="policy-test-") as folder:
        password = secrets.token_urlsafe(24)
        os.environ.update(
            DATA_DIR=folder, MANAGER_USERNAME="lab-manager",
            MANAGER_PASSWORD_HASH=PasswordHasher().hash(password),
            SESSION_COOKIE_SECURE="false",
        )
        from app.config import DATA_DIR
        from app.main import app
        from app.policies.database import engine
        check("isolated data location", DATA_DIR == Path(folder).resolve())
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            lab = Lab(sock.getsockname()[1], folder)
            config = uvicorn.Config(app, log_level="warning", loop="asyncio")
            server = uvicorn.Server(config)
            thread = Thread(target=server.run, kwargs={"sockets": [sock]})
            thread.start()
            try:
                for _ in range(200):
                    if server.started or not thread.is_alive():
                        break
                    time.sleep(0.05)
                check("temporary API started", server.started)
                check("healthy", lab.api("/api/health")["status"] == "healthy")
                lab.api(BASE, want=401)
                login = {"username": "lab-manager", "password": password}
                lab.api("/api/auth/login", json.dumps(login).encode())
                yield lab
                lab.api("/api/auth/logout", b"")
                lab.api(BASE, want=401)
                check("signed-out access denied", True)
            finally:
                server.should_exit = True
                thread.join(timeout=15)
                engine.dispose()


def sample_pdf():
    stream = BytesIO()
    pdf = canvas.Canvas(stream, pagesize=(595, 842))
    pdf.setFont("Helvetica-Bold", 19)
    pdf.drawString(50, 780, "Claims policy")
    pdf.setFont("Helvetica", 11)
    pdf.drawString(50, 745, "Submit claims within 45 days.")
    pdf.drawString(50, 720, "- Include a receipt.")
    pdf.showPage()
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, 780, "Limits")
    pdf.setFont("Helvetica", 11)
    pdf.drawString(50, 750, "The standard limit is listed below.")
    pdf.grid([50, 210, 370], [720, 690, 660])
    for x, y, value in [
        (60, 700, "Item"), (220, 700, "Limit"),
        (60, 670, "Taxi"), (220, 670, "PKR 1500"),
    ]:
        pdf.drawString(x, y, value)
    pdf.drawString(50, 625, "Approved exceptions require a reason.")
    pdf.save()
    return stream.getvalue()


def sample_word():
    stream = BytesIO()
    doc = Document()
    doc.add_heading("Leave", level=1)
    doc.add_heading("Annual", level=2)
    doc.add_paragraph("Employees receive 20 days of leave.")
    doc.add_paragraph("Ask your manager.", style="List Bullet")
    grid = doc.add_table(rows=2, cols=2)
    for row, values in zip(grid.rows, [("Type", "Days"), ("Annual", "20")]):
        for cell, text in zip(row.cells, values):
            cell.text = text
    doc.add_paragraph("Part-time leave is prorated.")
    doc.save(stream)
    return stream.getvalue()


def run():
    with isolated_api() as lab:
        raw = sample_pdf()
        pdf = lab.upload("Travel", "travel.pdf", raw)
        word = lab.upload("Leave", "leave.docx", sample_word())
        check("queued", pdf["state"] == "queued")
        lab.api(BASE + "/" + pdf["version_id"], want=409)
        lab.api(BASE + "/unknown", want=404)
        lab.worker()
        a, b = lab.layout(pdf), lab.layout(word)
        check("both extracted", a["state"] == b["state"] == "extracted")
        check("two PDF pages", a["pages"] == 2)
        p = a["blocks"]
        check("PDF heading and list", p[0]["kind"] == "heading"
              and p[2]["kind"] == "list")
        check("PDF sentence", "45 days" in p[1]["text"] and p[1]["page"] == 1)
        t = next(x for x in p if x["kind"] == "table")
        check("page 2 table and box", t["page"] == 2 and len(t["box"]) == 4)
        check("PDF header, row and value", t["headers"][1] == "Limit"
              and t["rows"][0] == {"row": 2, "cells": ["Taxi", "PKR 1500"]})
        check("PDF reading order", p[-2] == t and "exceptions" in p[-1]["text"])
        w = b["blocks"]
        check("Word paragraph", w[2]["paragraph"] == 3
              and "20 days" in w[2]["text"])
        check("Word headings", w[2]["heading"] == ["Leave", "Annual"])
        check("Word list and table", w[3]["kind"] == "list"
              and w[4]["table"] == 1 and w[4]["headers"][1] == "Days")
        check("Word row and order", w[4]["rows"][0]["cells"][1] == "20"
              and "prorated" in w[5]["text"])
        check("identity", a["version_id"] == pdf["version_id"]
              and b["policy_id"] == word["policy_id"])
        same = lab.upload("Travel", "renamed.pdf", raw, 200)
        check("repeat returns original job", same["id"] == pdf["id"])
        lab.worker()
        check("no extra attempt", lab.layout(pdf)["attempt"] == 1)
        check("unpublished", lab.api("/api/policies") == [])
        check("no activation", all(
            x["active_version_id"] is None for x in lab.api(UPLOAD)
        ))
        check("saved layouts", len(list(lab.folder.rglob("layout-1.json"))) == 2)
    print("SPRINT 05 PASSED")


if __name__ == "__main__":
    run()