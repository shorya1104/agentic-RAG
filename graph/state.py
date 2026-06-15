from typing import TypedDict


class AgentState(TypedDict):

    thread_id: str

    user_id: int

    query: str

    expanded_query: str    # populated by document_agent (query rewriter)

    info_is_sufficient: bool # populated by evaluate_agent

    retrieved_docs: list   # populated by retrieval_agent

    context: str

    answer: str

    validation: str        # "PASS" or "FAIL" set by validation_agent

    retry_count: int       # tracks how many re-generation attempts have been made