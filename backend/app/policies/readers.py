"""Extract ordered evidence. Positions in the result start at 1."""

import re
from statistics import median

import pdfplumber
from docx import Document
from docx.table import Table

from . import scan


def add_table(rows, location, blocks, issues):
    if len(rows) < 2 or not rows[0]:
        issues.append(f"{location}: check the table structure.")
    if not rows:
        return
    if any(cell is None for row in rows for cell in row):
        issues.append(f"{location}: check merged or missing cells.")
    grid = [[(cell or "").strip() for cell in row] for row in rows]
    if not all(grid[0]) or any(len(r) != len(grid[0]) for r in grid):
        issues.append(f"{location}: check headers and row lengths.")
    blocks.append({
        **location, "kind": "table", "headers": grid[0],
        "rows": [
            {"row": n, "cells": cells}
            for n, cells in enumerate(grid[1:], start=2)
        ],
    })


def word_blocks(path, blocks, issues):
    doc = Document(path)
    headings = {}
    paragraph = table = 0
    for item in doc.iter_inner_content():
        if isinstance(item, Table):
            table += 1
            rows = [[cell.text for cell in row.cells] for row in item.rows]
            loc = {"table": table, "heading": list(headings.values())}
            add_table(rows, loc, blocks, issues)
            continue

        paragraph += 1
        text = item.text.strip()
        if item._p.xpath(".//w:drawing | .//w:pict"):
            issues.append(f"Word paragraph {paragraph}: check embedded image.")
        if not text:
            continue
        style = item.style.name if item.style else ""
        match = re.fullmatch(r"Heading (\d+)", style)
        if match or style == "Title":
            level = int(match[1]) if match else 0
            headings = {k: v for k, v in headings.items() if k < level}
            headings[level] = text
            kind = "heading"
        elif style.startswith("List") or item._p.xpath("./w:pPr/w:numPr"):
            kind = "list"
        else:
            kind = "paragraph"
        blocks.append({
            "kind": kind, "text": text, "paragraph": paragraph,
            "heading": list(headings.values()),
        })


def box(bounds):
    return [round(float(n), 2) for n in bounds]


def native_page(page, number, headings, blocks, issues):
    tables = page.find_tables()

    def outside_tables(obj):
        if obj["object_type"] != "char":
            return True
        x = (obj["x0"] + obj["x1"]) / 2
        y = (obj["top"] + obj["bottom"]) / 2
        for table in tables:
            left, top, right, bottom = table.bbox
            if left <= x <= right and top <= y <= bottom:
                return False
        return True

    body = page.filter(outside_tables)
    lines = body.extract_text_lines(return_chars=True)
    sizes = [c["size"] for c in body.chars if c["text"].strip()]
    normal = median(sizes) if sizes else 11
    events = [(t.bbox[1], t.bbox[0], "table", t) for t in tables]
    events += [(l["top"], l["x0"], "line", l) for l in lines]
    table_no = 0
    start = len(blocks)
    for _, _, event, item in sorted(events, key=lambda e: e[:2]):
        if event == "table":
            table_no += 1
            loc = {
                "page": number, "table": table_no, "box": box(item.bbox),
                "heading": list(headings.values()),
            }
            add_table(item.extract(), loc, blocks, issues)
            continue

        text = item["text"].strip()
        if not text:
            continue
        chars = item["chars"]
        size = max((c["size"] for c in chars), default=normal)
        bold = bool(chars) and all(
            "bold" in c["fontname"].lower() for c in chars
            if c["text"].strip()
        )
        if re.match(r"^([-*\u2022]|\d+[.)]|[a-zA-Z][.)])\s+", text):
            kind = "list"
        elif len(text) <= 120 and (size > normal * 1.17 or bold):
            kind = "heading"
            level = 1 if size >= 17 else 2
            for key in list(headings):
                if key >= level:
                    del headings[key]
            headings[level] = text
        else:
            kind = "paragraph"

        bounds = box([item[k] for k in ("x0", "top", "x1", "bottom")])
        prev = blocks[-1] if len(blocks) > start else None
        if (kind == "paragraph" and prev and prev["kind"] == kind
                and 0 <= bounds[1] - prev["box"][3] <= 0.42 * size
                and abs(bounds[0] - prev["box"][0]) <= 5):
            prev["text"] += " " + text
            prev["box"][2] = max(bounds[2], prev["box"][2])
            prev["box"][3] = bounds[3]
            continue
        blocks.append({
            "page": number, "kind": kind, "text": text, "box": bounds,
            "heading": list(headings.values()),
        })
    if len(blocks) == start:
        issues.append(f"Page {number}: no readable native blocks.")


def extract(path):
    blocks, issues, headings = [], [], {}
    pages = None

    def scanned(number):
        block, problem = scan.read_scan(path, number)
        if block:
            blocks.append({**block, "page": number})
        if problem:
            issues.append(problem)

    suffix = path.suffix.lower()
    if suffix == ".docx":
        word_blocks(path, blocks, issues)
    elif suffix == ".pdf":
        with pdfplumber.open(path) as pdf:
            pages = len(pdf.pages)
            for number, page in enumerate(pdf.pages, 1):
                try:
                    area = page.width * page.height
                    large_image = any(
                        img["width"] * img["height"] > area * 0.35
                        for img in page.images
                    )
                    letters = "".join(c["text"] for c in page.chars)
                    if not letters.strip() or (
                        large_image and len(letters.strip()) < 100
                    ):
                        scanned(number)
                    else:
                        native_page(page, number, headings, blocks, issues)
                        if large_image:
                            issues.append(
                                f"Page {number}: check text over a large image."
                            )
                except Exception as exc:
                    raise RuntimeError(f"Page {number}: {exc}") from exc
                finally:
                    page.close()
    elif suffix in {".png", ".jpg", ".jpeg"}:
        pages = 1
        scanned(1)
    else:
        raise ValueError("Unsupported document type.")

    if not blocks and not issues:
        issues.append("Document has no readable content.")
    for position, block in enumerate(blocks, 1):
        block["order"] = position
    return {"pages": pages, "blocks": blocks, "issues": issues}