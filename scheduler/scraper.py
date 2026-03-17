"""Scraper pipeline: fetch X posts for one account, chunk, embed, and store in Qdrant.

Usage:
    python -m scheduler.scraper --username <x_username>
    # or set TARGET_USERNAME in .env and run without --username
"""

from __future__ import annotations

import argparse
import hashlib
import logging
import uuid

import structlog
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams
from sentence_transformers import SentenceTransformer
from x_scraper import scrape_accounts

from scheduler.config import settings

logger = structlog.get_logger()


# ---------------------------------------------------------------------------
# Chunking
# ---------------------------------------------------------------------------


def chunk_post(post: dict, chunk_size: int = 500) -> list[dict]:
    """Split a post's content into chunks of at most *chunk_size* characters.

    Tweets are at most 280 characters, so this usually produces a single chunk.
    The function exists to handle longer scraped content gracefully.
    """
    content = post["content"]
    if not content:
        return []

    if len(content) <= chunk_size:
        return [{**post, "chunk_index": 0, "chunk_text": content}]

    chunks: list[dict] = []
    for i, start in enumerate(range(0, len(content), chunk_size)):
        chunk_text = content[start : start + chunk_size].strip()
        if chunk_text:
            chunks.append({**post, "chunk_index": i, "chunk_text": chunk_text})
    return chunks


# ---------------------------------------------------------------------------
# Qdrant helpers
# ---------------------------------------------------------------------------


def _point_id(x_id: str, chunk_index: int) -> str:
    """Derive a deterministic UUID from the tweet ID and chunk index."""
    key = f"{x_id}:{chunk_index}"
    return str(uuid.UUID(hashlib.md5(key.encode()).hexdigest()))


def ensure_collection(
    client: QdrantClient, collection_name: str, vector_size: int
) -> None:
    """Create the Qdrant collection if it does not already exist."""
    existing = {c.name for c in client.get_collections().collections}
    if collection_name not in existing:
        client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
        )
        logger.info("collection_created", collection=collection_name, vector_size=vector_size)
    else:
        logger.info("collection_exists", collection=collection_name)


def embed_and_store(
    chunks: list[dict],
    model: SentenceTransformer,
    client: QdrantClient,
    collection_name: str,
) -> int:
    """Embed *chunks* and upsert them into Qdrant. Returns the number of points stored."""
    if not chunks:
        logger.info("no_chunks_to_store")
        return 0

    texts = [c["chunk_text"] for c in chunks]
    logger.info("embedding_start", num_chunks=len(texts))
    vectors = model.encode(texts, show_progress_bar=True, normalize_embeddings=True)

    points: list[PointStruct] = []
    for chunk, vector in zip(chunks, vectors):
        points.append(
            PointStruct(
                id=_point_id(chunk["x_id"], chunk["chunk_index"]),
                vector=vector.tolist(),
                payload={
                    "x_id": chunk["x_id"],
                    "account_username": chunk["username"],
                    "content": chunk["content"],
                    "chunk_text": chunk["chunk_text"],
                    "chunk_index": chunk["chunk_index"],
                    "posted_at": chunk["posted_at"],
                    "likes": chunk["likes"],
                    "retweets": chunk["retweets"],
                    "replies": chunk["replies"],
                },
            )
        )

    client.upsert(collection_name=collection_name, points=points, wait=True)
    logger.info("qdrant_upsert_done", count=len(points), collection=collection_name)
    return len(points)


# ---------------------------------------------------------------------------
# Orchestration
# ---------------------------------------------------------------------------


def run_scraper(username: str | None = None) -> None:
    """End-to-end pipeline: scrape → chunk → embed → store."""
    target = username or settings.target_username
    if not target:
        raise ValueError(
            "No username provided. Pass --username or set TARGET_USERNAME in .env"
        )

    logger.info("pipeline_start", username=target, hours_lookback=settings.hours_lookback)

    # 1. Scrape
    posts = scrape_accounts([target], hours_lookback=settings.hours_lookback)
    if not posts:
        logger.info("pipeline_done_no_posts", username=target)
        return

    # 2. Chunk
    all_chunks: list[dict] = []
    for post in posts:
        logger.info("creating_chunk_for_tweet", content=post["content"][:50])
        all_chunks.extend(chunk_post(post, chunk_size=settings.chunk_size))

    logger.info("chunks_ready", total=len(all_chunks))

    # 3. Load embedding model
    logger.info("loading_embedding_model", model=settings.embedding_model)
    model = SentenceTransformer(settings.embedding_model)
    vector_size: int = model.get_sentence_embedding_dimension()  # type: ignore[assignment]

    # 4. Ensure Qdrant collection exists
    qdrant = QdrantClient(url=settings.qdrant_url)
    ensure_collection(qdrant, settings.qdrant_collection, vector_size)

    # 5. Embed and store
    stored = embed_and_store(all_chunks, model, qdrant, settings.qdrant_collection)
    logger.info("pipeline_done", username=target, posts=len(posts), stored=stored)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG)
    structlog.configure(
        wrapper_class=structlog.make_filtering_bound_logger(logging.DEBUG),
        processors=[
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.dev.ConsoleRenderer(),
        ],
    )

    parser = argparse.ArgumentParser(
        description="Scrape X posts and store embeddings in Qdrant."
    )
    parser.add_argument(
        "--username",
        "-u",
        help="X username to scrape (overrides TARGET_USERNAME env var)",
    )
    args = parser.parse_args()
    run_scraper(username=args.username)
