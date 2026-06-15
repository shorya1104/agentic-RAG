import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

UPLOAD_DIR = BASE_DIR / "uploads"
DATA_DIR = BASE_DIR / "data"

UPLOAD_DIR.mkdir(exist_ok=True)
DATA_DIR.mkdir(exist_ok=True)

# =====================================================
# Models
# =====================================================

EMBEDDING_MODEL_PATH = (
    BASE_DIR /
    "models_local" /
    "embeddings" /
    "bge-m3"
)

LLM_MODEL_PATH = (
    BASE_DIR /
    "models_local" /
    "qwen" /
    "qwen2.5-3b"
)

# =====================================================
# Qdrant
# =====================================================

QDRANT_HOST = os.environ.get("QDRANT_HOST", "localhost")

QDRANT_PORT = int(os.environ.get("QDRANT_PORT", 6333))

COLLECTION_NAME = "documents"

VECTOR_SIZE = 1024

# =====================================================
# Chunking
# =====================================================

CHUNK_SIZE = 1000

CHUNK_OVERLAP = 150

TOP_K = 5

# =====================================================
# Hybrid Retrieval
# =====================================================

# Candidate pool fetched by EACH retriever (dense + BM25)
# before RRF fusion. Larger pool = more recall, slower re-ranking.
RETRIEVAL_CANDIDATE_K = 20

# Final number of documents returned to the LLM after re-ranking
RETRIEVAL_FINAL_K = 5

# Cross-encoder model for re-ranking
RERANKER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"

# =====================================================
# Logging
# =====================================================

LOG_LEVEL = "INFO"