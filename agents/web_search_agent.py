import time

from duckduckgo_search import DDGS
from config.logging_config import get_logger

logger = get_logger(__name__)


def web_search_agent(state: dict) -> dict:
    """
    Web Search Agent (Fallback):
    Triggered when local documents do not contain enough info.
    Performs a live web search using DuckDuckGo and appends the findings
    to the existing context.
    """

    query = state["query"]
    context = state.get("context", "")
    thread_id = state.get("thread_id", "unknown")

    logger.info(
        f"[web_search_agent] ENTER — "
        f"thread_id='{thread_id}' "
        f"query='{query[:80]}'"
    )

    logger.info("[web_search_agent] Searching the web via DuckDuckGo...")
    t = time.time()

    web_results = []
    try:
        results = DDGS().text(query, max_results=3)
        for r in results:
            title = r.get('title', 'No Title')
            body = r.get('body', 'No snippet')
            href = r.get('href', 'No URL')
            web_results.append(f"Source: {title} ({href})\n{body}")
    except Exception as e:
        logger.error(f"[web_search_agent] DDGS search failed: {e}")
        web_results.append("Web search failed or timed out.")

    elapsed = round(time.time() - t, 2)
    
    web_context = "\n\n".join(web_results)
    
    # Combine findings
    combined_context = context
    if combined_context:
        combined_context += "\n\n--- EXTERNAL WEB FINDINGS ---\n\n"
    else:
        combined_context = "--- EXTERNAL WEB FINDINGS ---\n\n"
        
    combined_context += web_context

    logger.info(
        f"[web_search_agent] EXIT — "
        f"Found {len(web_results)} web results. "
        f"Appended to context. elapsed={elapsed}s"
    )

    return {"context": combined_context}
