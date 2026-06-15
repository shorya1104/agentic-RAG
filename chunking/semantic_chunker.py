import time

from config.logging_config import get_logger
from langchain_experimental.text_splitter import SemanticChunker
from embeddings.embedding_model import embeddings

logger = get_logger(__name__)

logger.debug("[semantic_chunker] Initialising SemanticChunker with BGE-M3 embeddings")
t0 = time.time()

semantic_splitter = SemanticChunker(embeddings)

logger.info(
    f"[semantic_chunker] SemanticChunker ready — "
    f"elapsed={round(time.time()-t0, 2)}s"
)


def split_semantic(docs: list) -> list:
    """Group documents by semantic similarity using the embedding model."""

    logger.debug(
        f"[split_semantic] Splitting {len(docs)} recursive piece(s) semantically"
    )
    t = time.time()

    result = semantic_splitter.split_documents(docs)

    logger.debug(
        f"[split_semantic] Done — output_chunks={len(result)}  "
        f"elapsed={round(time.time()-t, 3)}s"
    )
    return result