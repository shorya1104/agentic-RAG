import time

from config.logging_config import get_logger
from models.llm import generate_response

logger = get_logger(__name__)


def evaluate_agent(state: dict) -> dict:
    """
    Evaluate Agent:
    Reads the user's query and the retrieved local context.
    Decides if the context contains enough information to answer the query.
    If YES -> info_is_sufficient = True
    If NO  -> info_is_sufficient = False
    """

    query = state["query"]
    context = state["context"]
    thread_id = state.get("thread_id", "unknown")

    logger.info(
        f"[evaluate_agent] ENTER — "
        f"thread_id='{thread_id}' "
        f"query='{query[:80]}'"
    )

    if not context.strip():
        logger.warning("[evaluate_agent] Context is empty — marking info as insufficient.")
        return {"info_is_sufficient": False}

    prompt = f"""You are an evaluator for an AI system.
Your job is to determine if the provided CONTEXT contains enough information to accurately answer the user's QUESTION.

CONTEXT:
{context}

QUESTION:
{query}

If the context contains enough information, reply with exactly one word: YES
If the context does NOT contain enough information, reply with exactly one word: NO

Your reply (YES or NO only):"""

    logger.debug("[evaluate_agent] Sending evaluation prompt to LLM")
    t = time.time()

    # We only need a single word response
    raw_response = generate_response(prompt, max_tokens=10).strip()
    elapsed = round(time.time() - t, 2)

    upper_response = raw_response.upper()
    info_is_sufficient = True

    if "NO" in upper_response and "YES" not in upper_response:
        info_is_sufficient = False
    elif "YES" in upper_response:
        info_is_sufficient = True
    else:
        # Default to True if confused to prevent unnecessary web searches
        logger.warning(
            f"[evaluate_agent] Unexpected LLM response: '{raw_response}' "
            f"— defaulting to YES"
        )
        info_is_sufficient = True

    logger.info(
        f"[evaluate_agent] EXIT — "
        f"info_is_sufficient={info_is_sufficient}  "
        f"raw_response='{raw_response}'  "
        f"elapsed={elapsed}s"
    )

    return {"info_is_sufficient": info_is_sufficient}
