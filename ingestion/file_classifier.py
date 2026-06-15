from pathlib import Path

from config.logging_config import get_logger

logger = get_logger(__name__)

SUPPORTED_TYPES = {
    # Documents
    ".pdf":  "pdf",
    ".docx": "docx",
    ".txt":  "txt",
    ".md":   "markdown",
    
    # Code files
    ".py":   "code",
    ".js":   "code",
    ".ts":   "code",
    ".jsx":  "code",
    ".tsx":  "code",
    ".java": "code",
    ".cpp":  "code",
    ".c":    "code",
    ".cs":   "code",
    ".html": "code",
    ".css":  "code",
    ".json": "code",
    ".go":   "code",
    ".rs":   "code",
    ".sh":   "code",
    ".yaml": "code",
    ".yml":  "code",
}


def classify_file(file_path: str) -> str:
    """Return the file type string, or 'unsupported' if not recognised."""

    ext = Path(file_path).suffix.lower()
    file_type = SUPPORTED_TYPES.get(ext, "unsupported")

    if file_type == "unsupported":
        logger.warning(
            f"[classify_file] Unsupported extension '{ext}' — file='{file_path}'"
        )
    else:
        logger.debug(
            f"[classify_file] file='{file_path}' → type='{file_type}'"
        )

    return file_type