import time
import logging
from pathlib import Path

from config.logging_config import get_logger
from config.settings import EMBEDDING_MODEL_PATH

logger = get_logger(__name__)

# ── Debug path info ───────────────────────────────────────────────────────────
logger.info(f"[embedding_model] EMBEDDING_MODEL_PATH = {EMBEDDING_MODEL_PATH}")
logger.info(f"[embedding_model] Path exists = {Path(EMBEDDING_MODEL_PATH).exists()}")

from langchain_huggingface import HuggingFaceEmbeddings

# ── Load embedding model ──────────────────────────────────────────────────────
logger.info("[embedding_model] Loading HuggingFaceEmbeddings (BGE-M3) on CPU...")
t0 = time.time()

embeddings = HuggingFaceEmbeddings(
    model_name=str(EMBEDDING_MODEL_PATH),
    model_kwargs={"device": "cpu"},
    encode_kwargs={"normalize_embeddings": True}
)

elapsed = round(time.time() - t0, 2)
logger.info(f"[embedding_model] Embedding model loaded in {elapsed}s")