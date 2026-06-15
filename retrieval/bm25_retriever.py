"""
retrieval/bm25_retriever.py
===========================
BM25 keyword-based retriever that operates on the same document chunks
already stored in Qdrant.

How it works:
  - On every query, it receives the candidate docs from Qdrant (dense retrieval)
    plus optionally a larger pool fetched without a score filter.
  - BM25 scores each chunk against the query using term frequency / inverse
    document frequency (classic keyword matching).
  - Used in combination with dense scores via RRF (Reciprocal Rank Fusion).
"""

import re
from typing import List

from rank_bm25 import BM25Okapi
from langchain_core.documents import Document

from config.logging_config import get_logger

logger = get_logger(__name__)


def _tokenise(text: str) -> List[str]:
    """Lower-case, strip punctuation, split into word tokens."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return text.split()


def bm25_rank(
    query: str,
    docs: List[Document],
) -> List[tuple]:
    """
    Score a list of documents against the query using BM25Okapi.

    Returns:
        List of (score: float, doc: Document) sorted by score descending.
    """

    if not docs:
        logger.warning("[bm25_rank] Received empty document list — returning empty")
        return []

    logger.debug(
        f"[bm25_rank] Scoring {len(docs)} docs against "
        f"query='{query[:60]}'"
    )

    tokenised_corpus = [_tokenise(doc.page_content) for doc in docs]
    tokenised_query  = _tokenise(query)

    bm25 = BM25Okapi(tokenised_corpus)
    scores = bm25.get_scores(tokenised_query)   # ndarray of float scores

    ranked = sorted(
        zip(scores, docs),
        key=lambda x: x[0],
        reverse=True,
    )

    logger.debug(
        f"[bm25_rank] Top BM25 scores: "
        f"{[round(s, 3) for s, _ in ranked[:5]]}"
    )

    return ranked   # [(score, Document), ...]
