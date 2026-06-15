import time
from config.logging_config import get_logger
from models.llm import generate_response

logger = get_logger(__name__)


def document_agent(state: dict) -> dict:
    """
    Document Agent / Query Rewriter:
    Reads the user's raw query and optimizes it for retrieval.
    It extracts relevant code keywords, document keywords, function names,
    and formats them as a rich, dense search string.
    """

    query = state["query"]
    thread_id = state.get("thread_id", "unknown")

    logger.info(
        f"[document_agent] ENTER — "
        f"thread_id='{thread_id}' "
        f"query='{query[:80]}'"
    )

    prompt = f"""You are a search query optimization expert for an Agentic RAG system that stores BOTH prose documents and raw source code files.

The user has asked the following question:
"{query}"

Your job is to expand this question into a rich, dense search string containing the most important keywords.
- Include synonyms and alternative phrasings.
- If the question is about code, explicitly extract likely function names, variable names, classes, or file extensions (e.g. .py, .js).
- Strip out conversational filler words ("what is", "how do I", "please tell me").
- Keep it under 50 words.

Return ONLY the optimized search string, nothing else.
"""

    logger.debug("[document_agent] Sending query optimization prompt to LLM")
    t = time.time()

    # Small token limit since we only want a short search string
    expanded_query = generate_response(prompt, max_tokens=100).strip()
    elapsed = round(time.time() - t, 2)

    logger.info(
        f"[document_agent] EXIT — "
        f"expanded_query='{expanded_query[:80]}' "
        f"elapsed={elapsed}s"
    )

    return {"expanded_query": expanded_query}