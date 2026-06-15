import uuid

from config.logging_config import get_logger

logger = get_logger(__name__)


def create_thread_id() -> str:
    """Generate a new unique UUID string for a chat thread."""

    thread_id = str(uuid.uuid4())
    logger.debug(f"[create_thread_id] Generated thread_id='{thread_id}'")
    return thread_id