import time

from langchain_core.documents import Document

from config.logging_config import get_logger
from chunking.markdown_chunker import split_markdown
from chunking.recursive_chunker import split_recursive
from chunking.semantic_chunker import split_semantic

logger = get_logger(__name__)


def hybrid_chunk(markdown_text: str, source: str) -> list:
    """
    3-layer chunking:
      Layer 1 — MarkdownHeaderTextSplitter  (structure-aware sections)
      Layer 2 — RecursiveCharacterTextSplitter (size-bounded)
      Layer 3 — SemanticChunker  (semantically coherent groups)
    """

    logger.info(
        f"[hybrid_chunk] START — source='{source}'  "
        f"markdown_len={len(markdown_text)} chars"
    )
    t_total = time.time()

    # ── Layer 1: Markdown header split ───────────────────────────────────────
    logger.debug("[hybrid_chunk] Layer 1 — Markdown header split")
    t = time.time()
    markdown_docs = split_markdown(markdown_text)
    logger.info(
        f"[hybrid_chunk] Layer 1 done — sections={len(markdown_docs)}  "
        f"elapsed={round(time.time()-t, 2)}s"
    )

    final_chunks = []
    chunk_id = 0

    for idx, md_doc in enumerate(markdown_docs):
        section = md_doc.metadata.get("h1", "(no h1)")
        subsection = md_doc.metadata.get("h2", "")
        logger.debug(
            f"[hybrid_chunk] Processing section {idx+1}/{len(markdown_docs)} "
            f"— '{section} > {subsection}'  "
            f"content_len={len(md_doc.page_content)} chars"
        )

        # ── Layer 2: Recursive split ─────────────────────────────────────────
        t = time.time()
        recursive_docs = split_recursive(md_doc.page_content)
        logger.debug(
            f"[hybrid_chunk] Layer 2 — recursive pieces={len(recursive_docs)}  "
            f"elapsed={round(time.time()-t, 3)}s"
        )

        # ── Layer 3: Semantic split ──────────────────────────────────────────
        t = time.time()
        semantic_docs = split_semantic(recursive_docs)
        logger.debug(
            f"[hybrid_chunk] Layer 3 — semantic chunks={len(semantic_docs)}  "
            f"elapsed={round(time.time()-t, 3)}s"
        )

        for doc in semantic_docs:
            chunk_id += 1
            metadata = {
                "source": source,
                "chunk_id": chunk_id,
                "section": md_doc.metadata.get("h1", ""),
                "subsection": md_doc.metadata.get("h2", ""),
                "sub_subsection": md_doc.metadata.get("h3", ""),
            }
            final_chunks.append(Document(page_content=doc.page_content, metadata=metadata))

    total_elapsed = round(time.time() - t_total, 2)
    logger.info(
        f"[hybrid_chunk] COMPLETE — total_chunks={len(final_chunks)}  "
        f"total_elapsed={total_elapsed}s  source='{source}'"
    )

    return final_chunks