import fitz   # PyMuPDF

from config.logging_config import get_logger

logger = get_logger(__name__)


def load_pdf(file_path: str) -> list:
    """
    Extract text from every page of a PDF using PyMuPDF.

    Returns: List of {'page': int, 'text': str}
    """

    logger.info(f"[load_pdf] Opening PDF — file='{file_path}'")

    doc = fitz.open(file_path)
    total_pages = len(doc)
    logger.info(f"[load_pdf] PDF opened — total_pages={total_pages}")

    pages = []
    total_chars = 0

    for page_num in range(total_pages):
        page = doc[page_num]
        text = page.get_text()
        total_chars += len(text)
        pages.append({"page": page_num + 1, "text": text})
        logger.debug(
            f"[load_pdf] Page {page_num+1}/{total_pages} "
            f"— chars={len(text)}"
        )

    doc.close()
    logger.info(
        f"[load_pdf] Done — file='{file_path}'  "
        f"pages={total_pages}  total_chars={total_chars}"
    )

    return pages