"""Create six fictional policies, or check the manager's finished uploads."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

from app.config import DATA_DIR

DEST = DATA_DIR / "demo_pdfs"

POLICIES = [
    ("01-leave", "Annual Leave", "HR-101",
     "Full-time employees receive 20 days of annual leave.",
     "Part-time leave is prorated by contracted hours.",
     "Leave year", "20 days"),

    ("02-expenses", "Expense Claims", "FIN-202",
     "Submit expense claims within 45 calendar days of purchase.",
     "Finance may grant a written travel extension.",
     "Filing period", "45 days"),

    ("03-remote", "Remote Work", "OPS-303",
     "Employees may work remotely two days per week.",
     "On-site support shifts require attendance.",
     "Weekly allowance", "2 days"),

    ("04-training", "Learning Budget", "LND-404",
     "Eligible staff may claim PKR 25000 per year for training.",
     "Mandatory safety training uses a separate budget.",
     "Annual allowance", "PKR 25000"),

    ("05-travel", "Business Travel", "TRV-505",
     "Request travel approval at least 10 days before departure.",
     "An urgent client visit may receive expedited approval.",
     "Advance notice", "10 days"),

    ("06-records", "Records Retention", "REC-606",
     "Keep expense records for seven years.",
     "An active review extends the retention period.",
     "Retention", "7 years"),
]


def image_page(pdf, lines):
    font_file = Path(os.environ["WINDIR"]) / "Fonts" / "arial.ttf"
    font = ImageFont.truetype(str(font_file), 50)
    image = Image.new("RGB", (1900, 1450), "white")
    pen = ImageDraw.Draw(image)

    for i, line in enumerate(lines):
        pen.text((100, 150 + 150 * i), line, font=font, fill="black")

    pdf.drawImage(ImageReader(image), 0, 250, width=595, height=454)


def generate():
    DEST.mkdir(parents=True, exist_ok=True)

    for slug, title, code, rule, exception, label, value in POLICIES:
        path = DEST / (slug + ".pdf")

        if path.exists():
            print("Kept existing", path)
            continue

        pdf = canvas.Canvas(
            str(path), pagesize=(595, 842), invariant=1
        )
        pdf.setTitle(title)

        if slug == "06-records":
            image_page(pdf, [
                "Records Retention", "Fictional policy REC 606",
                rule, exception, "Standard period is 7 years.",
            ])
        else:
            pdf.setFillColorRGB(0.05, 0.18, 0.29)
            pdf.setFont("Helvetica-Bold", 21)
            pdf.drawString(52, 774, title)

            pdf.setFont("Helvetica", 11)
            pdf.drawString(
                52, 747, code + "    /   Fictional training policy"
            )

            pdf.setFont("Helvetica-Bold", 15)
            pdf.drawString(52, 682, "Standard rule")

            pdf.setFont("Helvetica", 12)
            pdf.drawString(52, 654, rule)
            pdf.drawString(52, 620, "- Keep supporting documents.")
            pdf.drawString(52, 594, "- Send questions to the policy owner.")

            pdf.setFont("Helvetica-Bold", 15)
            pdf.drawString(52, 540, "Exception")

            pdf.setFont("Helvetica", 12)
            pdf.drawString(52, 513, exception)

            pdf.setStrokeColorRGB(0.2, 0.4, 0.5)
            pdf.grid([52, 295, 540], [455, 415, 375])

            pdf.drawString(65, 430, "Measure")
            pdf.drawString(308, 430, "Standard")
            pdf.drawString(65, 390, label)
            pdf.drawString(308, 390, value)

            if slug == "05-travel":
                pdf.showPage()
                image_page(pdf, [
                    "Travel approval form",
                    "Include the travel dates.",
                    "Attach the approval letter.",
                ])

        pdf.save()
        print(title, path)


def verify():
    from sqlalchemy import func, select
    from app.policies.models import Policy, PolicyVersion, ProcessingJob
    from app.policies.database import SessionLocal
    from app.policies.results import Reading, layout_path, records
    from app.policies.service import list_reader_policies
    from app.policies.storage import resolve_original_path

    expected = {s + ".pdf": t for s, t, *_ in POLICIES}

    with SessionLocal() as db:
        for model in (Policy, PolicyVersion, ProcessingJob, Reading):
            count = db.scalar(select(func.count()).select_from(model))

            if count != 6:
                raise SystemExit(
                    f"{model.__name__}: expected 6, found {count}"
                )

        rows = db.execute(records()).all()

        for job, version, policy, reading in rows:
            name = version.original_filename

            if name not in expected or policy.title != expected.pop(name):
                raise SystemExit(f"Unexpected title or file: {name}")

            if (not reading or reading.state != "extracted" or reading.issues
                    or reading.attempt != job.attempts or job.state != "succeeded"
                    or version.state != "pending" or policy.active_version_id):
                raise SystemExit(
                    f"{name}: refresh the library and inspect status"
                )

            layout = layout_path(version, job.attempts)
            data = json.loads(layout.read_text(encoding="utf-8"))

            original = resolve_original_path(version.storage_path)
            checksum = sha256(original.read_bytes()).hexdigest()

            if (checksum != sha256((DEST / name).read_bytes()).hexdigest()
                    or checksum != version.sha256 or data["sha256"] != checksum
                    or data["version_id"] != version.id or not data["blocks"]):
                raise SystemExit(f"{name}: check original and layout")

            kinds = {block["kind"] for block in data["blocks"]}

            if name.startswith(("05-", "06-")) and "ocr" not in kinds:
                raise SystemExit(f"{name}: expected OCR")

            if not name.startswith("06-") and "table" not in kinds:
                raise SystemExit(f"{name}: expected the reference table")

            print("PASS", name, sorted(kinds))

    if expected or list_reader_policies():
        raise SystemExit("Review the catalog and publication state.")

    print("DEMO PASSED: 6 extracted, 0 public")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()

    if args.verify:
        verify()
    else:
        generate()