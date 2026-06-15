"""
agents/retrieval_agent.py
=========================
Full hybrid retrieval pipeline:

  Step 1 — Dense retrieval (BGE-M3 embeddings via Qdrant)
            Fetch RETRIEVAL_CANDIDATE_K docs using cosine similarity.

  Step 2 — BM25 keyword retrieval
            Score the SAME candidate pool with BM25 (no extra Qdrant call).

  Step 3 — RRF Fusion
            Merge dense-ranked and BM25-ranked lists using Reciprocal Rank
            Fusion into a single unified ranking (candidate_k * 2 unique docs).

  Step 4 — Cross-encoder Re-ranking
            Score every fused candidate against the query using the
            ms-marco-MiniLM-L-6-v2 cross-encoder, return top RETRIEVAL_FINAL_K.

Why hybrid?
  - Dense retrieval excels at semantic / paraphrase matching
    ("capital of France" → finds "Paris is the seat of French government")
  - BM25 excels at exact keyword matching
    ("GDPR Article 17" → finds chunks containing that exact phrase)
  - Together they cover each other's blind spots.

Why re-rank?
  - Both retrievers optimise for recall (find relevant docs)
  - The cross-encoder optimises for precision (score them accurately)
  - This two-stage approach is the industry standard for RAG quality.
"""

import time
from typing import List

from langchain_core.documents import Document
from qdrant_client.models import Filter, FieldCondition, MatchValue

from config.logging_config import get_logger
from config.settings import RETRIEVAL_CANDIDATE_K, RETRIEVAL_FINAL_K
from vectorstore.qdrant_store import qdrant_manager
from retrieval.bm25_retriever import bm25_rank
from retrieval.rrf_fusion import reciprocal_rank_fusion
from retrieval.reranker import rerank

logger = get_logger(__name__)


def retrieval_agent(state: dict) -> dict:
    """
    Hybrid retrieval agent:
        Dense (BGE-M3) + BM25 → RRF Fusion → Cross-Encoder Re-ranking
    """

    user_id = state["user_id"]
    query   = state["query"]
    expanded_query = state.get("expanded_query", query)

    logger.info(
        f"[retrieval_agent] ── START ── "
        f"thread_id='{state.get('thread_id')}' "
        f"user_id={user_id} "
        f"query='{query[:80]}' "
        f"expanded='{expanded_query[:80]}'"
    )

    # ── User-scoped Qdrant filter ─────────────────────────────────────────────
    qdrant_filter = Filter(
        must=[
            FieldCondition(
                key="metadata.user_id",
                match=MatchValue(value=user_id),
            )
        ]
    )

    # ════════════════════════════════════════════════════════════════
    # STEP 1 — Dense retrieval (BGE-M3 embeddings)
    # ════════════════════════════════════════════════════════════════
    logger.info(
        f"[retrieval_agent] Step 1/4 — Dense retrieval "
        f"(k={RETRIEVAL_CANDIDATE_K}, user_id={user_id})"
    )
    t = time.time()

    dense_docs: List[Document] = qdrant_manager.vectorstore.similarity_search(
        expanded_query,
        k=RETRIEVAL_CANDIDATE_K,
        filter=qdrant_filter,
    )

    logger.info(
        f"[retrieval_agent] Step 1/4 done — "
        f"dense_docs={len(dense_docs)}  elapsed={round(time.time()-t, 3)}s"
    )

    if not dense_docs:
        logger.warning(
            f"[retrieval_agent] No dense results for user_id={user_id}. "
            f"Check that documents were uploaded and indexed."
        )
        return {"retrieved_docs": [], "context": ""}

    # ════════════════════════════════════════════════════════════════
    # STEP 2 — BM25 keyword retrieval on the SAME candidate pool
    # ════════════════════════════════════════════════════════════════
    logger.info(
        f"[retrieval_agent] Step 2/4 — BM25 keyword scoring "
        f"on {len(dense_docs)} candidates"
    )
    t = time.time()

    bm25_scored = bm25_rank(expanded_query, dense_docs)          # [(score, doc), ...]
    bm25_docs   = [doc for _, doc in bm25_scored]       # sorted best-first

    logger.info(
        f"[retrieval_agent] Step 2/4 done — "
        f"bm25_docs={len(bm25_docs)}  elapsed={round(time.time()-t, 3)}s"
    )

    # ════════════════════════════════════════════════════════════════
    # STEP 3 — RRF Fusion (dense ranking + BM25 ranking)
    # ════════════════════════════════════════════════════════════════
    logger.info(
        f"[retrieval_agent] Step 3/4 — RRF fusion of 2 ranked lists"
    )
    t = time.time()

    fused_docs: List[Document] = reciprocal_rank_fusion(
        ranked_lists=[dense_docs, bm25_docs],
        top_k=RETRIEVAL_CANDIDATE_K,    # keep candidate pool before re-ranking
    )

    logger.info(
        f"[retrieval_agent] Step 3/4 done — "
        f"fused_unique={len(fused_docs)}  elapsed={round(time.time()-t, 3)}s"
    )

    # ════════════════════════════════════════════════════════════════
    # STEP 4 — Cross-encoder re-ranking → select final top_k
    # ════════════════════════════════════════════════════════════════
    logger.info(
        f"[retrieval_agent] Step 4/4 — Cross-encoder re-ranking "
        f"{len(fused_docs)} candidates → top {RETRIEVAL_FINAL_K}"
    )
    t = time.time()

    final_docs: List[Document] = rerank(
        query=query,
        docs=fused_docs,
        top_k=RETRIEVAL_FINAL_K,
    )

    elapsed = round(time.time() - t, 2)
    context = "\n\n".join([doc.page_content for doc in final_docs])

    logger.info(
        f"[retrieval_agent] Step 4/4 done — "
        f"final_docs={len(final_docs)}  context_len={len(context)} chars  "
        f"elapsed={elapsed}s"
    )

    logger.info(
        f"[retrieval_agent] ── COMPLETE ── "
        f"pipeline: dense({len(dense_docs)}) + bm25({len(bm25_docs)}) "
        f"→ rrf({len(fused_docs)}) → rerank → final({len(final_docs)})"
    )

    return {
        "retrieved_docs": final_docs,
        "context": context,
    }