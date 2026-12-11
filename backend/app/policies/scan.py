"""Read image files and selected PDF pages locally with Tesseract."""

import csv
from io import BytesIO, StringIO
import math
import os
from pathlib import Path
import shutil
import subprocess

from PIL import Image, ImageOps
import pypdfium2 as pdfium

ENABLED = True
MAX_PIXELS = 25_000_000
MIN_MEAN = 80
MIN_WORD = 50


def render(path, number):
    if path.suffix.lower() != ".pdf":
        with Image.open(path) as im:
            if im.width * im.height > MAX_PIXELS:
                raise ValueError("Image exceeds the pixel limit.")
            rgba = ImageOps.exif_transpose(im).convert("RGBA")
            paper = Image.new("RGB", rgba.size, "white")
            paper.paste(rgba, mask=rgba.getchannel("A"))
            return paper

    with pdfium.PdfDocument(str(path)) as pdf:
        page = pdf[number - 1]
        try:
            width, height = page.get_size()
            if min(width, height) <= 0:
                raise ValueError("Invalid PDF page size.")
            scale = min(300 / 72, math.sqrt(24_000_000 / (width * height)))
            if math.ceil(width * scale) * math.ceil(height * scale) > MAX_PIXELS:
                raise ValueError("Page exceeds the pixel limit.")
            bitmap = page.render(scale=scale)
            try:
                return bitmap.to_pil().convert("RGB")
            finally:
                bitmap.close()
        finally:
            page.close()


def assess(tsv, number):
    lines, scores = {}, []
    for row in csv.DictReader(StringIO(tsv), delimiter="\t", quoting=csv.QUOTE_NONE):
        word = (row.get("text") or "").strip()
        if row["level"] != "5" or not word:
            continue
        key = (row["block_num"], row["par_num"], row["line_num"])
        lines.setdefault(key, []).append(word)
        scores.append(float(row["conf"]))

    if not scores:
        return None, f"Page {number}: blank or unreadable. Inspect the original."
    text = "\n".join(" ".join(words) for words in lines.values())
    mean = sum(scores) / len(scores)
    problem = None
    if (len(scores) < 3 or mean < MIN_MEAN or min(scores) < MIN_WORD
            or sum(ch.isalnum() for ch in text) < 8):
        problem = (
            f"Page {number}: uncertain OCR. Check the scan "
            f"(mean {mean:.1f}, lowest {min(scores):.1f})."
        )
    return {
        "kind": "ocr", "text": text, "heading": [],
        "confidence": round(mean, 1), "lowest": round(min(scores), 1),
        "words": len(scores),
    }, problem


def read_scan(path, number):
    exe = (os.getenv("TESSERACT_CMD") or shutil.which("tesseract")
           or r"C:\Program Files\Tesseract-OCR\tesseract.exe")
    if not Path(exe).is_file():
        raise RuntimeError("Set TESSERACT_CMD to tesseract.exe.")
    with render(path, number) as image:
        gray = ImageOps.autocontrast(ImageOps.grayscale(image))
        buf = BytesIO()
        gray.save(buf, "PNG", dpi=(300, 300))
    args = [exe, "stdin", "stdout", "-l", "eng", "--psm", "6", "tsv"]
    try:
        result = subprocess.run(
            args, input=buf.getvalue(), capture_output=True, timeout=90,
        )
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(f"Page {number}: OCR timed out.") from exc
    if result.returncode:
        raise RuntimeError(f"Page {number}: OCR failed. Check English data.")
    return assess(result.stdout.decode("utf-8-sig"), number)