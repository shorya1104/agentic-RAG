from config.logging_config import get_logger
from database.crud import save_message, get_messages

logger = get_logger(__name__)


def save_user_message(thread_id: str, content: str) -> None:
    """Persist a user message to the chat database."""

    logger.debug(
        f"[save_user_message] thread_id='{thread_id}'  "
        f"content_len={len(content)} chars"
    )
    save_message(thread_id, "user", content)
    logger.debug(f"[save_user_message] Saved — thread_id='{thread_id}'")


def save_ai_message(thread_id: str, content: str) -> None:
    """Persist an AI (assistant) message to the chat database."""

    logger.debug(
        f"[save_ai_message] thread_id='{thread_id}'  "
        f"content_len={len(content)} chars"
    )
    save_message(thread_id, "assistant", content)
    logger.debug(f"[save_ai_message] Saved — thread_id='{thread_id}'")


def load_conversation(thread_id: str) -> list:
    """
    Load full conversation history for a thread.

    Returns: List of {'role': str, 'content': str}
    """

    logger.debug(f"[load_conversation] Loading history for thread_id='{thread_id}'")

    messages = get_messages(thread_id)
    history  = [{"role": m.role, "content": m.content} for m in messages]

    logger.info(
        f"[load_conversation] Loaded {len(history)} message(s) "
        f"for thread_id='{thread_id}'"
    )
    return history