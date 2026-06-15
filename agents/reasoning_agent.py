import time

from config.logging_config import get_logger
from models.llm import generate_response
from memory.conversation_memory import save_user_message, save_ai_message

logger = get_logger(__name__)


def reasoning_agent(state: dict) -> dict:
    """
    Reasoning agent — constructs a context-grounded prompt and calls
    the local LLM to generate an answer.
    """

    query     = state["query"]
    context   = state["context"]
    thread_id = state["thread_id"]

    logger.info(
        f"[reasoning_agent] ENTER — "
        f"thread_id='{thread_id}' "
        f"query='{query[:80]}' "
        f"context_len={len(context)} chars"
    )

    # Persist user message to chat DB
    logger.debug(f"[reasoning_agent] Saving user message to DB — thread_id='{thread_id}'")
    save_user_message(thread_id, query)

    if not context.strip():
        logger.warning(
            "[reasoning_agent] Context is EMPTY — LLM will have no grounding. "
            "Check that documents were uploaded and indexed."
        )

    prompt = f"""
You are a helpful assistant.

Answer ONLY using the provided context.

Context:
{context}

Question:
{query}

Answer:
"""

    logger.debug(
        f"[reasoning_agent] Sending prompt to LLM — "
        f"prompt_len={len(prompt)} chars"
    )
    t = time.time()

    answer = generate_response(prompt)

    elapsed = round(time.time() - t, 2)
    logger.info(
        f"[reasoning_agent] LLM responded — "
        f"answer_len={len(answer)} chars  "
        f"elapsed={elapsed}s"
    )
    logger.debug(f"[reasoning_agent] Answer preview: '{answer[:120].strip()}'")

    # Persist AI message to chat DB
    logger.debug(f"[reasoning_agent] Saving AI message to DB — thread_id='{thread_id}'")
    save_ai_message(thread_id, answer)

    retry_count = state.get("retry_count", 0) + 1   # increment on every run
    logger.info(
        f"[reasoning_agent] EXIT — thread_id='{thread_id}' "
        f"retry_count now={retry_count}"
    )
    return {
        "answer": answer,
        "retry_count": retry_count,
    }
