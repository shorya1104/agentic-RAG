import time

from config.logging_config import get_logger

logger = get_logger(__name__)

logger.debug("[docling_loader] Initialising DocumentConverter (Docling)")
t0 = time.time()

from docling.document_converter import DocumentConverter

converter = DocumentConverter()

logger.info(
    f"[docling_loader] DocumentConverter ready — "
    f"elapsed={round(time.time()-t0, 2)}s"
)


from ingestion.file_classifier import classify_file
from pathlib import Path

def convert_to_markdown(file_path: str) -> str:
    """Convert any document to Markdown (bypasses Docling for raw code files)."""

    logger.info(f"[convert_to_markdown] START — file='{file_path}'")
    t = time.time()
    
    file_type = classify_file(file_path)
    
    if file_type == "code":
        logger.info(f"[convert_to_markdown] Code file detected. Bypassing Docling.")
        ext = Path(file_path).suffix.lstrip(".")
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()
        markdown = f"```{ext}\n{content}\n```"
    else:
        logger.debug(f"[convert_to_markdown] Using Docling for file_type='{file_type}'")
        result = converter.convert(file_path)
        markdown = result.document.export_to_markdown()

    elapsed = round(time.time() - t, 2)
    logger.info(
        f"[convert_to_markdown] DONE — file='{file_path}'  "
        f"markdown_len={len(markdown)} chars  elapsed={elapsed}s"
    )

    return markdown