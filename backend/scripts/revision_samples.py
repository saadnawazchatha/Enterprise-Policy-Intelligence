"""Two small, fictional versions for the final browser exercise."""

from io import BytesIO

from reportlab.pdfgen.canvas import Canvas

from app.config import DATA_DIR


def revision(days):
    output = BytesIO()

    doc = Canvas(output, pagesize=(595, 842), invariant=1)

    doc.setTitle("Practice filing policy")

    doc.setFont("Helvetica-Bold", 20)
    doc.drawString(50, 770, "Practice filing policy")

    doc.setFont("Helvetica", 12)
    doc.drawString(50, 727, "LAB-707 / Fictional staff exercise")
    doc.drawString(50, 690, f"Submit forms within {days} calendar days.")
    doc.drawString(50, 653, "Exception: A manager may extend the deadline.")

    doc.save()

    return output.getvalue()


if __name__ == "__main__":
    folder = DATA_DIR / "practice"
    folder.mkdir(exist_ok=True, parents=True)

    for count in (30, 45):
        path = folder / f"practice-{count}.pdf"
        content = revision(count)

        if path.exists() and path.read_bytes() != content:
            raise SystemExit(f"Different file already exists at {path}")

        if not path.exists():
            path.write_bytes(content)

        print(path)