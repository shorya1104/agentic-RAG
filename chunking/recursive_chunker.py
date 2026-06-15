import time

from config.logging_config import get_logger
from langchain_text_splitters import RecursiveCharacterTextSplitter

logger = get_logger(__name__)

recursive_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=150,
    length_function=len,
)
logger.debug(
    "[recursive_chunker] RecursiveCharacterTextSplitter initialised "
    "(chunk_size=1000  overlap=150)"
)


def split_recursive(text: str) -> list:
    """Split text into fixed-size overlapping chunks."""

    logger.debug(
        f"[split_recursive] Splitting — input_len={len(text)} chars"
    )
    t = time.time()

    docs = recursive_splitter.create_documents([text])

    logger.debug(
        f"[split_recursive] Done — pieces={len(docs)}  "
        f"elapsed={round(time.time()-t, 4)}s"
    )
    return docs