"""
config/logging_config.py
========================
Central logging configuration for the entire Agentic RAG app.

Usage in any module:
    from config.logging_config import get_logger
    logger = get_logger(__name__)
"""

import logging
import logging.handlers
from pathlib import Path

# ── Directory ────────────────────────────────────────────────────────────────
LOG_DIR = Path(__file__).resolve().parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

LOG_FILE = LOG_DIR / "app.log"

# ── Format ───────────────────────────────────────────────────────────────────
LOG_FORMAT = (
    "%(asctime)s | %(levelname)-8s | %(name)-35s | %(message)s"
)
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# ── Root logger setup (runs once at import) ───────────────────────────────────
def _setup_root_logger() -> None:
    root = logging.getLogger()

    if root.handlers:           # already configured — don't double-add
        return

    root.setLevel(logging.DEBUG)

    formatter = logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT)

    # Console handler  — INFO and above
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    # Rotating file handler  — DEBUG and above, max 5 MB × 3 backups
    file_handler = logging.handlers.RotatingFileHandler(
        LOG_FILE,
        maxBytes=5 * 1024 * 1024,   # 5 MB
        backupCount=3,
        encoding="utf-8"
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    root.addHandler(console_handler)
    root.addHandler(file_handler)


_setup_root_logger()


def get_logger(name: str) -> logging.Logger:
    """Return a named logger.  Call as:  logger = get_logger(__name__)"""
    return logging.getLogger(name)
