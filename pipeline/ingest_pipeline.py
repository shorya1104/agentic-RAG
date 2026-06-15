import time

from config.logging_config import get_logger
from ingestion.docling_loader import convert_to_markdown
from chunking.hybrid_chunker import hybrid_chunk
from vectorstore.qdrant_store import qdrant_manager

logger = get_logger(__name__)


def ingest_document(file_path: str, user_id: int = None) -> int:
    """
    Full ingestion pipeline:
      1. Convert file → Markdown (Docling)
      2. Hybrid-chunk the Markdown
      3. Tag chunks with user_id
      4. Upload chunks to Qdrant

    Returns the number of chunks stored.
    """

    logger.info(f"[ingest_document] ── START ── file='{file_path}' user_id={user_id}")
    pipeline_start = time.time()

    # ── Step 1: Document → Markdown ──────────────────────────────────────────
    logger.info(f"[ingest_document] Step 1/4 — Converting to Markdown via Docling")
    t = time.time()
    markdown = convert_to_markdown(file_path)
    logger.info(
        f"[ingest_document] Step 1/4 done — markdown_len={len(markdown)} chars  "
        f"elapsed={round(time.time()-t, 2)}s"
    )

    # ── Step 2: Hybrid chunking ───────────────────────────────────────────────
    logger.info(f"[ingest_document] Step 2/4 — Hybrid chunking")
    t = time.time()
    chunks = hybrid_chunk(markdown, file_path)
    logger.info(
        f"[ingest_document] Step 2/4 done — chunks={len(chunks)}  "
        f"elapsed={round(time.time()-t, 2)}s"
    )

    # ── Step 3: Tag each chunk with user_id ───────────────────────────────────
    if user_id:
        logger.info(f"[ingest_document] Step 3/4 — Tagging {len(chunks)} chunks with user_id={user_id}")
        for chunk in chunks:
            chunk.metadata["user_id"] = user_id
        logger.info(f"[ingest_document] Step 3/4 done — all chunks tagged")
    else:
        logger.warning("[ingest_document] Step 3/4 — No user_id provided; chunks are unscoped")

    # ── Step 4: Upload to Qdrant ──────────────────────────────────────────────
    logger.info(f"[ingest_document] Step 4/4 — Uploading {len(chunks)} chunks to Qdrant")
    t = time.time()
    qdrant_manager.add_documents(chunks)
    logger.info(
        f"[ingest_document] Step 4/4 done — elapsed={round(time.time()-t, 2)}s"
    )

    total_elapsed = round(time.time() - pipeline_start, 2)
    logger.info(
        f"[ingest_document] ── COMPLETE ── file='{file_path}' "
        f"chunks={len(chunks)} total_elapsed={total_elapsed}s"
    )

    return len(chunks)