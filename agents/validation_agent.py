import time

from config.logging_config import get_logger
from models.llm import generate_response

logger = get_logger(__name__)

MAX_RETRIES = 2   # maximum re-generation attempts before giving up


def validation_agent(state: dict) -> dict:
    """
    Validation agent — asks the LLM to verify whether the generated
    answer is grounded in the retrieved context.

    - Returns validation="PASS" → workflow ends, answer is returned
    - Returns validation="FAIL" → workflow routes back to reasoning_agent
      (up to MAX_RETRIES times, then forces PASS to avoid infinite loops)
    """

    context     = state["context"]
    answer      = state["answer"]
    retry_count = state.get("retry_count", 0)

    logger.info(
        f"[validation_agent] ENTER — "
        f"thread_id='{state.get('thread_id')}' "
        f"retry_count={retry_count} "
        f"answer_len={len(answer)} chars  "
        f"context_len={len(context)} chars"
    )

    # ── Guard: if we have already retried MAX_RETRIES times, force PASS ──────
    if retry_count >= MAX_RETRIES:
        logger.warning(
            f"[validation_agent] Max retries ({MAX_RETRIES}) reached — "
            f"forcing PASS to avoid infinite loop. "
            f"thread_id='{state.get('thread_id')}'"
        )
        return {"validation": "PASS"}

    # ── Guard: if context is empty, validation is meaningless ────────────────
    if not context.strip():
        logger.warning(
            "[validation_agent] Context is empty — cannot validate grounding. "
            "Forcing PASS."
        )
        return {"validation": "PASS"}

    # ── Strict prompt: only PASS or FAIL, nothing else ───────────────────────
    prompt = (
        "You are a strict fact-checker.\n"
        "Read the CONTEXT and the ANSWER carefully.\n"
        "If every claim in the ANSWER is directly supported by the CONTEXT, "
        "reply with exactly one word: PASS\n"
        "If any claim in the ANSWER is NOT supported by the CONTEXT, "
        "reply with exactly one word: FAIL\n\n"
        f"CONTEXT:\n{context}\n\n"
        f"ANSWER:\n{answer}\n\n"
        "Your reply (PASS or FAIL only):"
    )

    logger.debug("[validation_agent] Sending validation prompt to LLM")
    t = time.time()

    raw_response = generate_response(prompt, max_tokens=10)   # short output
    elapsed      = round(time.time() - t, 2)

    # ── Parse the LLM response into a clean PASS / FAIL ──────────────────────
    upper = raw_response.strip().upper()

    if "PASS" in upper:
        verdict = "PASS"
    elif "FAIL" in upper:
        verdict = "FAIL"
    else:
        # Unexpected output — treat as PASS to not punish the user
        verdict = "PASS"
        logger.warning(
            f"[validation_agent] Unexpected LLM response: '{raw_response[:50]}' "
            f"— defaulting to PASS"
        )

    logger.info(
        f"[validation_agent] EXIT — "
        f"verdict='{verdict}'  raw='{raw_response.strip()[:30]}'  "
        f"elapsed={elapsed}s  retry_count={retry_count}"
    )

    if verdict == "FAIL":
        logger.warning(
            f"[validation_agent] FAIL — answer not grounded in context. "
            f"Will retry reasoning. thread_id='{state.get('thread_id')}' "
            f"retry_count={retry_count + 1}/{MAX_RETRIES}"
        )

    return {"validation": verdict}