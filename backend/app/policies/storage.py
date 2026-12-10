import hashlib
import os
import re
import shutil

from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO
from uuid import UUID

from app.config import (
    DATA_DIR,
    POLICY_FILES_DIR,
)


@dataclass(frozen=True)
class StoredDocument:
    """Metadata describing a successfully stored document."""

    absolute_path: Path
    relative_path: str
    file_size: int
    sha256: str


def store_original_document(
    policy_id: str,
    version_id: str,
    original_filename: str,
    source: BinaryIO,
) -> StoredDocument:
    """Store an original policy document in persistent storage."""

    # Normalize UUIDs to ensure safe directory names.
    policy_id = str(UUID(policy_id))
    version_id = str(UUID(version_id))

    version_directory = (
        POLICY_FILES_DIR / policy_id / version_id
    )

    # Use a controlled filename rather than the user filename.
    extension = Path(original_filename).suffix.lower()

    if not re.fullmatch(r"\.[a-z0-9]{1,10}", extension):
        extension = ""

    filename = f"original{extension}"

    destination = version_directory / filename
    temporary_path = version_directory / "upload.tmp"

    # Create a new version directory without overwriting files.
    version_directory.mkdir(
        parents=True,
        exist_ok=False,
    )

    checksum = hashlib.sha256()
    file_size = 0

    try:
        # Write in chunks to avoid loading the entire file into RAM.
        with temporary_path.open("xb") as output:

            while True:
                chunk = source.read(1024 * 1024)

                if not chunk:
                    break

                output.write(chunk)

                checksum.update(chunk)
                file_size += len(chunk)

            # Flush document contents to disk.
            output.flush()
            os.fsync(output.fileno())

        if file_size == 0:
            raise ValueError("Cannot store an empty document.")

        # Finalize the original file only after writing succeeds.
        os.replace(temporary_path, destination)

        return StoredDocument(
            absolute_path=destination,
            relative_path=destination.relative_to(
                DATA_DIR
            ).as_posix(),
            file_size=file_size,
            sha256=checksum.hexdigest(),
        )

    except Exception:
        # Remove incomplete files if storage fails.
        shutil.rmtree(
            version_directory,
            ignore_errors=True,
        )

        raise


def resolve_original_path(storage_path: str) -> Path:
    """Resolve a stored relative path safely."""

    path = (DATA_DIR / storage_path).resolve()
    storage_root = POLICY_FILES_DIR.resolve()

    # Prevent access outside the policy storage directory.
    if not path.is_relative_to(storage_root):
        raise ValueError("Invalid policy storage path.")

    if not path.is_file():
        raise FileNotFoundError("Original document not found.")

    return path


def remove_staged_document(document: StoredDocument):
    """Clean up a newly staged file after a catalog failure."""

    version_directory = document.absolute_path.parent

    shutil.rmtree(
        version_directory,
        ignore_errors=True,
    )