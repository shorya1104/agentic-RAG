"""
retrieval/reranker.py
=====================
Cross-encoder re-ranker using the ms-marco-MiniLM-L-6-v2 model.

A cross-encoder is fundamentally different from a bi-encoder (used for
dense retrieval):
  - Bi-encoder:    query & doc embedded SEPARATELY → cosine similarity
                   Fast at search time; approximate
  - Cross-encoder: query & doc passed TOGETHER → single relevance score
                   Slower (O(n) forward passes) but much more accurate

Pipeline:
  1. Hybrid retrieval fetches a larger candidate pool (top_k * 3)
  2. Cross-encoder re-scores every candidate against the query
  3. Return the top_k highest-scoring documents

Model: cross-encoder/ms-marco-MiniLM-L-6-v2
  - Trained on MS-MARCO passage ranking
  - ~22M parameters, runs fast on CPU
  - Output: a single relevance logit (higher = more relevant)
"""

import time
from typing import List

from sentence_transformers import CrossEncoder
from langchain_core.documents import Document

from config.logging_config import get_logger

logger = get_logger(__name__)

# ── Load cross-encoder model once at import ────────────────────────────────────
RERANKER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"

logger.info(f"[reranker] Loading cross-encoder model: {RERANKER_MODEL}")
t0 = time.time()

cross_encoder = CrossEncoder(RERANKER_MODEL, max_length=512)

logger.info(f"[reranker] Cross-encoder loaded in {round(time.time()-t0, 2)}s")


def rerank(
    query: str,
    docs: List[Document],
    top_k: int = 5,
) -> List[Document]:
    """
    Re-rank a candidate list of documents using the cross-encoder.

    Args:
        query:  The user's question.
        docs:   Candidate documents from hybrid retrieval (larger pool).
        top_k:  Number of top documents to return after re-ranking.

    Returns:
        top_k documents sorted by cross-encoder relevance score (best first).
    """

    if not docs:
        logger.warning("[rerank] Empty document list — nothing to re-rank")
        return []

    logger.info(
        f"[rerank] Re-ranking {len(docs)} candidates → "
        f"selecting top {top_k}  query='{query[:60]}'"
    )

    # Build (query, passage) pairs for the cross-encoder
    pairs = [(query, doc.page_content) for doc in docs]

    t = time.time()
    scores = cross_encoder.predict(pairs)   # ndarray of relevance scores
    elapsed = round(time.time() - t, 2)

    # Zip scores with docs, sort descending
    scored_docs = sorted(
        zip(scores, docs),
        key=lambda x: x[0],
        reverse=True,
    )

    top_docs = [doc for _, doc in scored_docs[:top_k]]

    logger.info(
        f"[rerank] Done — candidates={len(docs)}  returning={len(top_docs)}  "
        f"elapsed={elapsed}s"
    )
    logger.debug(
        f"[rerank] Top cross-encoder scores: "
        f"{[round(float(s), 4) for s, _ in scored_docs[:top_k]]}"
    )

    return top_docs
