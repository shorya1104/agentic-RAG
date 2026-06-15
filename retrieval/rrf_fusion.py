"""
retrieval/rrf_fusion.py
=======================
Reciprocal Rank Fusion (RRF) — combines ranked lists from multiple
retrieval systems (dense vectors + BM25) into a single unified ranking.

Formula (per document, per ranker):
    RRF_score += 1 / (k + rank_position)

where k=60 is the standard constant that dampens the impact of very
highly-ranked documents from a single source.

Reference: Cormack, Clarke & Buettcher (2009) "Reciprocal Rank Fusion
outperforms Condorcet and individual Rank Learning Methods"
"""

from typing import List, Dict, Tuple

from langchain_core.documents import Document

from config.logging_config import get_logger

logger = get_logger(__name__)

RRF_K = 60   # standard RRF constant


def reciprocal_rank_fusion(
    ranked_lists: List[List[Document]],
    top_k: int = 10,
) -> List[Document]:
    """
    Fuse multiple ranked document lists using RRF.

    Args:
        ranked_lists:  List of ranked Document lists.
                       Each inner list is already sorted best-first.
        top_k:         Number of fused results to return.

    Returns:
        De-duplicated list of Documents sorted by fused RRF score (best first).
    """

    logger.debug(
        f"[rrf_fusion] Fusing {len(ranked_lists)} ranked lists — "
        f"sizes={[len(r) for r in ranked_lists]}  top_k={top_k}"
    )

    # Map: doc_id (page_content hash) → (score, Document)
    scores: Dict[int, Tuple[float, Document]] = {}

    for ranked_list in ranked_lists:
        for rank, doc in enumerate(ranked_list, start=1):
            doc_id = hash(doc.page_content)
            rrf_increment = 1.0 / (RRF_K + rank)
            if doc_id in scores:
                scores[doc_id] = (
                    scores[doc_id][0] + rrf_increment,
                    scores[doc_id][1],
                )
            else:
                scores[doc_id] = (rrf_increment, doc)

    # Sort by fused RRF score, descending
    fused = sorted(scores.values(), key=lambda x: x[0], reverse=True)

    result_docs = [doc for _, doc in fused[:top_k]]

    logger.info(
        f"[rrf_fusion] Done — unique_docs={len(scores)}  "
        f"returning top {len(result_docs)}"
    )
    logger.debug(
        f"[rrf_fusion] Top-3 RRF scores: "
        f"{[round(s, 5) for s, _ in fused[:3]]}"
    )

    return result_docs
