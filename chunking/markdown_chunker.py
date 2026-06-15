import time

from config.logging_config import get_logger
from langchain_text_splitters import MarkdownHeaderTextSplitter

logger = get_logger(__name__)

HEADERS = [
    ("#",    "h1"),
    ("##",   "h2"),
    ("###",  "h3"),
    ("####", "h4"),
]

markdown_splitter = MarkdownHeaderTextSplitter(headers_to_split_on=HEADERS)
logger.debug("[markdown_chunker] MarkdownHeaderTextSplitter initialised")


def split_markdown(markdown_text: str) -> list:
    """Split Markdown text into sections by header level."""

    logger.debug(
        f"[split_markdown] Splitting markdown — input_len={len(markdown_text)} chars"
    )
    t = time.time()

    docs = markdown_splitter.split_text(markdown_text)

    logger.debug(
        f"[split_markdown] Done — sections={len(docs)}  "
        f"elapsed={round(time.time()-t, 3)}s"
    )
    return docs