"""One persistent Qdrant collection, opened by the worker only."""

from contextlib import contextmanager
from functools import lru_cache
from hashlib import sha256
import os
from pathlib import Path

from fastembed import TextEmbedding
from qdrant_client import QdrantClient, models

from app.config import DATA_DIR

NAME = "bge_small_en_v15_384"
MODEL = "BAAI/bge-small-en-v1.5"
SIZE = 384


@lru_cache(maxsize=1)
def encoder():
    default = Path(os.environ["LOCALAPPDATA"]) / "PolicyRAG" / "models"
    cache = Path(os.environ.get("POLICY_MODEL_CACHE", default))
    cache.mkdir(exist_ok=True, parents=True)

    return TextEmbedding(
        model_name=MODEL,
        cache_dir=str(cache),
        threads=2
    )


@contextmanager
def store():
    client = QdrantClient(path=str(DATA_DIR / "qdrant"))

    try:
        if not client.collection_exists(NAME):
            client.create_collection(
                collection_name=NAME,
                vectors_config=models.VectorParams(
                    size=SIZE,
                    distance=models.Distance.COSINE
                ),
            )

        yield client

    finally:
        client.close()


def matches(field, value):
    return models.Filter(
        must=[
            models.FieldCondition(
                key=field,
                match=models.MatchValue(value=value)
            )
        ]
    )


def erase(client, field, value):
    client.delete(
        collection_name=NAME,
        wait=True,
        points_selector=models.FilterSelector(
            filter=matches(field, value)
        ),
    )


def indexed(client, field, value):
    cursor = None
    found = {}

    while True:
        batch, cursor = client.scroll(
            collection_name=NAME,
            scroll_filter=matches(field, value),
            limit=64,
            offset=cursor,
            with_payload=True,
            with_vectors=True,
        )

        for point in batch:
            if not point.vector or len(point.vector) != SIZE:
                raise ValueError("Missing or invalid embedding.")

            found[str(point.id)] = point.payload

        if cursor is None:
            return found


def manifest(pid, vid, rows):
    return {
        r["id"]: {
            "policy_id": pid,
            "version_id": vid,
            "passage_id": r["id"],
            "digest": sha256(r["body"].encode()).hexdigest(),
            "attempt": r["attempt"],
        }
        for r in rows
    }


def stage(client, pid, vid, rows):
    if not rows:
        raise ValueError("Cannot publish an empty version.")

    expected = manifest(pid, vid, rows)

    erase(client, "version_id", vid)

    for start in range(0, len(rows), 32):
        batch = rows[start:start + 32]

        embeddings = encoder().embed(
            [r["body"] for r in batch]
        )

        points = [
            models.PointStruct(
                id=row["id"],
                vector=vector.tolist(),
                payload=expected[row["id"]],
            )
            for row, vector in zip(
                batch, embeddings, strict=True
            )
        ]

        client.upsert(
            collection_name=NAME,
            points=points,
            wait=True
        )

    actual = indexed(client, "version_id", vid)

    if actual != expected:
        raise ValueError(
            "Incomplete vector index. Retry this version."
        )

    return actual