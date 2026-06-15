from config.logging_config import get_logger
from langgraph.graph import StateGraph, START, END
from graph.state import AgentState
from agents.document_agent import document_agent
from agents.retrieval_agent import retrieval_agent
from agents.evaluate_agent import evaluate_agent
from agents.web_search_agent import web_search_agent
from agents.reasoning_agent import reasoning_agent
from agents.validation_agent import validation_agent
from memory.checkpoint import checkpointer

logger = get_logger(__name__)

# ── Conditional routing functions ─────────────────────────────────────────────
def route_after_evaluation(state: dict) -> str:
    """
    Called after evaluate_agent completes.
    
    - info_is_sufficient == True  -> reasoning_agent
    - info_is_sufficient == False -> web_search_agent
    """
    sufficient = state.get("info_is_sufficient", True)
    if sufficient:
        logger.info("[route_after_evaluation] Sufficient info -> routing to reasoning_agent")
        return "reasoning_agent"
    else:
        logger.warning("[route_after_evaluation] Insufficient info -> routing to web_search_agent")
        return "web_search_agent"

def route_after_validation(state: dict) -> str:
    """
    Called after validation_agent completes.

    - PASS  → END   (return the answer to the user)
    - FAIL  → reasoning_agent  (re-generate with the same context)

    The validation_agent itself enforces MAX_RETRIES and forces PASS
    when the limit is hit, so this function never produces an infinite loop.
    """

    verdict     = state.get("validation", "PASS")
    retry_count = state.get("retry_count", 0)

    if verdict == "FAIL":
        logger.warning(
            f"[route_after_validation] FAIL detected — routing back to "
            f"reasoning_agent (retry_count={retry_count})"
        )
        return "reasoning_agent"   # re-generate
    else:
        logger.info(
            f"[route_after_validation] PASS — routing to END "
            f"(retry_count={retry_count})"
        )
        return END   # answer accepted


# ── Build graph ───────────────────────────────────────────────────────────────
logger.info("[workflow] Building LangGraph StateGraph")

builder = StateGraph(AgentState)

logger.debug("[workflow] Adding nodes")
builder.add_node("document_agent",   document_agent)
builder.add_node("retrieval_agent",  retrieval_agent)
builder.add_node("evaluate_agent",   evaluate_agent)
builder.add_node("web_search_agent", web_search_agent)
builder.add_node("reasoning_agent",  reasoning_agent)
builder.add_node("validation_agent", validation_agent)

logger.debug("[workflow] Adding edges")
builder.add_edge(START,              "document_agent")
builder.add_edge("document_agent",   "retrieval_agent")
builder.add_edge("retrieval_agent",  "evaluate_agent")

# Evaluate conditional routing
builder.add_conditional_edges(
    "evaluate_agent",
    route_after_evaluation,
    {
        "reasoning_agent": "reasoning_agent",
        "web_search_agent": "web_search_agent",
    }
)

builder.add_edge("web_search_agent", "reasoning_agent")
builder.add_edge("reasoning_agent",  "validation_agent")

# Validation conditional routing: PASS → END, FAIL → re-run reasoning_agent
builder.add_conditional_edges(
    "validation_agent",
    route_after_validation,
    {
        "reasoning_agent": "reasoning_agent",  # FAIL branch
        END: END,                               # PASS branch
    },
)

logger.debug(
    "[workflow] Edges: START->doc->retrieval->eval->(web_search)->reasoning->validation->END"
)

# ── Compile with SQLite checkpointer ─────────────────────────────────────────
logger.info("[workflow] Compiling graph with SqliteSaver checkpointer")
graph = builder.compile(checkpointer=checkpointer)
logger.info("[workflow] LangGraph compiled and ready")