"""Preview by default. Move old test data aside after explicit confirmation."""

import argparse
from datetime import datetime
from pathlib import Path

from app.config import DATA_DIR

BACKEND = Path(__file__).resolve().parents[1]
ROOT = BACKEND.parent
DATA = ROOT / "data"
TESTS = BACKEND / "tests"
NAMES = {f"sprint{n:02}_test.py" for n in range(1, 7)}
ALLOWED = {
    "policies", "sample_leave_policy.txt", "sprint04_samples",
    "auth.sqlite3", "policy_catalog.sqlite3", "reader.lock",
    "demo_pdfs", ".gitkeep", "desktop.ini",
} | NAMES


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    if Path.cwd().resolve() != BACKEND or DATA_DIR != DATA:
        raise SystemExit("Run from backend with DATA_DIR=../data.")
    if not DATA.is_dir() or DATA.is_symlink() or DATA.is_junction():
        raise SystemExit("Expected the ordinary project data directory.")
    if TESTS.exists() and (TESTS.is_junction() or TESTS.is_symlink()):
        raise SystemExit("Unexpected tests link. Stop and inspect.")
    if not (DATA / "policy_catalog.sqlite3").is_file():
        raise SystemExit("Expected the existing test catalog. Nothing moved.")
    items = sorted(DATA.iterdir())
    scripts = sorted(p for p in TESTS.glob("*.py") if p.name in NAMES)
    print("Review the entire contents of", DATA)
    for item in items + scripts:
        print(" ", item)
        if item.is_symlink() or item.is_junction():
            raise SystemExit("Unexpected link. Stop and inspect.")
    unknown = {item.name for item in items} - ALLOWED
    if unknown:
        raise SystemExit(f"Unexpected entries or active journals: {unknown}")
    if not args.apply:
        print("Preview only. Nothing moved.")
        return
    if input("Type RESET TEST DATA to archive these items: ") != "RESET TEST DATA":
        raise SystemExit("Cancelled.")
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = ROOT.parent / f"Policy-test-backup-{stamp}"
    backup.mkdir()
    saved_tests = backup / "tests"
    saved_tests.mkdir()
    print("Backup folder:", backup)
    moved = []
    try:
        for item in scripts:
            target = saved_tests / item.name
            item.rename(target)
            moved.append((target, item))
        old = backup / "data"
        DATA.rename(old)
        moved.append((old, DATA))
        DATA.mkdir()
    except OSError:
        for source, target in reversed(moved):
            if not target.exists():
                source.rename(target)
        raise
    print("Empty active data directory:", DATA)
    print("Set a fresh manager password before restarting the API.")


if __name__ == "__main__":
    main()