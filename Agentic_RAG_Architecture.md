# Complete Project Architecture: Agentic RAG

## 1. Introduction
This document provides a comprehensive technical overview of the Agentic Retrieval-Augmented Generation (RAG) application. It details the complete workflow, the multi-agent architecture, ingestion and retrieval pipelines, and the advanced mechanisms used to handle hallucinations and maximize accuracy.

---

## 2. System Architecture & Flask Connection
The application is built on a modern, decoupled Python stack:
- **Web Layer (Flask)**: The `app.py` Flask server handles all HTTP requests, user authentication (via `Flask-Login`), and file uploads. It acts as the API Gateway.
- **Database Layer**: SQLite/PostgreSQL manages structured relational data (users, metadata, chat logs). Qdrant (Vector DB) stores unstructured document embeddings.
- **Agentic Engine**: LangGraph is embedded directly into the Flask backend. When a user sends a message to the `/ask` route, Flask invokes the LangGraph state machine, passing the user's query into the multi-agent workflow, and waits for the final output to return to the UI.

---

## 3. The Ingestion Pipeline
When a user uploads a file, it enters the Ingestion Pipeline to be digitized and vectorized.

**Steps:**
1. **File Classification (`file_classifier.py`)**: Checks the file extension. 
2. **Text Extraction (`docling_loader.py`)**: 
   - **For Prose (PDF, Word)**: Uses the **Docling** framework to perfectly parse complex PDFs (including tables and columns) into clean Markdown.
   - **For Code (.py, .js)**: Bypasses Docling and natively wraps the raw UTF-8 text into Markdown code blocks to prevent parsing crashes.
3. **Hybrid Chunking (`hybrid_chunker.py`)**: The Markdown is split into small pieces (chunks) using a 3-layer approach:
   - **Markdown Header Splitter** (groups by `#` headers).
   - **Recursive Character Splitter** (enforces a hard 1000-character limit).
   - **Semantic Chunker** (uses the embedding model to group sentences by mathematical meaning).
4. **Vectorization (`qdrant_store.py`)**: Chunks are embedded using the **BGE-M3** model (creating 1024-dimensional vectors) and uploaded to the **Qdrant** database, tagged with the `user_id` for security.

---

## 4. The Agentic Workflow (5 Agents)
Instead of a simple script, this application uses a LangGraph State Machine containing 5 specialized AI agents. They pass an `AgentState` object back and forth.

1. **Document Agent (Query Optimizer)**
   - **Why use it?** Users ask messy, conversational questions.
   - **What it does:** Uses the Qwen LLM to extract keywords, function names, and concepts from the user's query, rewriting it into a dense, optimized search string.
2. **Retrieval Agent (The Searcher)**
   - **Why use it?** To find the right context chunks.
   - **What it does:** Executes the 4-stage Hybrid Retrieval Pipeline (detailed below) using the optimized query.
3. **Evaluate Agent (The Gatekeeper)**
   - **Why use it?** To prevent the LLM from guessing when documents don't have the answer.
   - **What it does:** Checks if the retrieved documents actually contain enough information to answer the user's question. If not, it routes the graph to the Web Search Agent.
4. **Web Search Agent (The Fallback)**
   - **Why use it?** To handle external knowledge queries.
   - **What it does:** Uses `duckduckgo-search` to pull live internet results and appends them to the context.
5. **Reasoning Agent (The Generator)**
   - **Why use it?** To synthesize the final answer.
   - **What it does:** Reads the query and the compiled context (local + web) and uses the Qwen LLM to generate a coherent answer.
6. **Validation Agent (The Fact Checker)**
   - **Why use it?** To completely eliminate hallucinations.
   - **What it does:** Reads the Reasoning Agent's answer and strictly grades it against the context.

---

## 5. The Retrieval Pipeline (How Accuracy is Increased)
Accuracy is maximized using a **4-Stage Hybrid Search** algorithm. Standard vector search often fails on exact keyword lookups.

**Steps:**
1. **Dense Search (Cosine Similarity)**: Uses Qdrant and BGE-M3 embeddings to find the top 20 chunks based on semantic meaning.
2. **Sparse Search (BM25)**: Uses the `rank_bm25` framework to score those same 20 chunks based on exact keyword matches (vital for code variables or legal clauses).
3. **RRF Fusion**: Mathematically merges the dense and sparse lists using Reciprocal Rank Fusion.
4. **Cross-Encoder Re-Ranking**: Uses the `ms-marco-MiniLM` model. It reads the user query and the chunks, grading their exact relationship out of 100, and returns the absolute best 5 chunks.

---

## 6. How Hallucination is Handled
Hallucinations are handled dynamically by the **Validation Agent**. 

Once the Reasoning Agent generates an answer, the LangGraph workflow routes to the Validation Agent. This agent asks the LLM: *"Is every claim in this answer directly supported by the context?"*
- If **PASS**: The graph ends, and the user receives the answer.
- If **FAIL**: The validation agent intercepts the bad answer and physically routes the LangGraph state machine *backwards* to the Reasoning Agent, forcing it to try again (with a strict limit of 2 retries to prevent infinite loops). This self-correcting loop mathematically guarantees a massive reduction in hallucinations.
