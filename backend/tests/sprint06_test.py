"""Keep sprint05_test.py beside this script for its isolated API helper."""

from io import BytesIO
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

from sprint05_test import BASE, UPLOAD, check, isolated_api


def image_bytes(kind="PNG", blank=False):
    image = Image.new("RGB", (1500, 730), "white")
    if not blank:
        font_path = Path(os.environ["WINDIR"]) / "Fonts" / "arial.ttf"
        font = ImageFont.truetype(str(font_path), 58)
        draw = ImageDraw.Draw(image)
        lines = [
            "Travel expense policy",
            "Submit claims within 45 days.",
            "Keep the original receipt.",
        ]
        for i, line in enumerate(lines):
            draw.text((90, 115 + i * 130), line, fill="black", font=font)
    buffer = BytesIO()
    image.save(buffer, format=kind, quality=96)
    return buffer.getvalue()


def mixed_pdf(picture):
    stream = BytesIO()
    pdf = canvas.Canvas(stream, pagesize=(600, 800))
    pdf.drawString(45, 740, "Travel approvals require a manager.")
    pdf.showPage()
    pdf.drawImage(ImageReader(BytesIO(picture)), 0, 245, 600, 292)
    pdf.showPage()
    pdf.showPage()
    pdf.save()
    return stream.getvalue()


def run():
    with isolated_api() as lab:
        from app.policies.scan import ENABLED, assess
        from app.policies.database import SessionLocal
        from app.policies.models import ProcessingJob

        check("Sprint 6 OCR enabled", ENABLED)
        picture = image_bytes()
        png = lab.upload("Image", "policy.png", picture)
        jpg = lab.upload("Photo", "policy.jpg", image_bytes("JPEG"))
        mixed = lab.upload("Mixed", "mixed.pdf", mixed_pdf(picture))
        blank = lab.upload("Blank", "blank.png", image_bytes(blank=True))
        broken = lab.upload("Recovery", "recover.png", picture)
        record = lab.api(UPLOAD + "/" + broken["policy_id"])
        path = (lab.folder / record["versions"][0]["storage_path"]).resolve()
        check("temp original only", path.is_relative_to(lab.folder.resolve()))
        path.write_bytes(b"deliberate damage in temporary test data")
        with SessionLocal.begin() as db:
            db.get(ProcessingJob, png["id"]).state = "running"

        lab.worker()
        for job in (png, jpg):
            data = lab.layout(job)
            block = data["blocks"][0]
            check("image result", data["state"] == "extracted")
            check("page reference", block["page"] == 1 and block["kind"] == "ocr")
            check("actual OCR", "45 days" in block["text"])
            check("confidence", 80 <= block["confidence"] <= 100)

        result = lab.layout(mixed)
        check("mixed PDF page count", result["pages"] == 3)
        check("native page kept", result["blocks"][0]["page"] == 1
              and "manager" in result["blocks"][0]["text"])
        check("scan on second page", any(
            b["page"] == 2 and b["kind"] == "ocr" and "45" in b["text"]
            for b in result["blocks"]
        ))
        check("review blocks publication", result["state"] == "review"
              and any("Page 3" in issue for issue in result["issues"]))
        empty = lab.layout(blank)
        check("blank image", empty["state"] == "review" and not empty["blocks"]
              and "Page 1" in empty["issues"][0])

        header = "level\tblock_num\tpar_num\tline_num\tconf\ttext\n"
        rows = "5\t1\t1\t1\t99\tWithin\n5\t1\t1\t1\t42\t45\n5\t1\t1\t1\t99\tdays\n"
        block, issue = assess(header + rows, 7)
        check("uncertain number flagged", "Page 7" in issue and block["lowest"] == 42)
        entries = {item["job_id"]: item for item in lab.api(BASE)}
        check("damaged source failed", entries[broken["id"]]["state"] == "failed")
        lab.api(BASE + "/" + broken["version_id"], want=409)
        path.write_bytes(picture)
        lab.worker("--retry")
        check("repaired document", lab.layout(broken)["state"] == "extracted")
        check("review attempted again", lab.layout(mixed)["attempt"] == 2)
        check("good job skipped", lab.layout(png)["attempt"] == 1)
        check("still five jobs", len(lab.api(BASE)) == 5)
        check("nothing published", lab.api("/api/policies") == [])
    print("SPRINT 06 PASSED")


if __name__ == "__main__":
    run()
    
