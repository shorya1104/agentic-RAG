import time

from config.logging_config import get_logger
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams
from langchain_qdrant import QdrantVectorStore
from config.settings import COLLECTION_NAME, VECTOR_SIZE, QDRANT_HOST, QDRANT_PORT
from embeddings.embedding_model import embeddings

logger = get_logger(__name__)


class QdrantManager:
    """Manages the connection to Qdrant and all vector-store operations."""

    def __init__(self):
        logger.info(
            f"[QdrantManager] Connecting to Qdrant at "
            f"{QDRANT_HOST}:{QDRANT_PORT}"
        )
        self.client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)
        logger.info("[QdrantManager] Connected to Qdrant successfully")

        self._create_collection()

        self.vectorstore = QdrantVectorStore(
            client=self.client,
            collection_name=COLLECTION_NAME,
            embedding=embeddings,
        )
        logger.info(
            f"[QdrantManager] QdrantVectorStore ready — "
            f"collection='{COLLECTION_NAME}'"
        )

    def _create_collection(self):
        """Create the Qdrant collection if it does not already exist."""

        logger.debug("[QdrantManager._create_collection] Checking existing collections")
        collections = self.client.get_collections()
        existing = [c.name for c in collections.collections]
        logger.debug(f"[QdrantManager._create_collection] Existing collections: {existing}")

        if COLLECTION_NAME not in existing:
            logger.info(
                f"[QdrantManager._create_collection] Collection '{COLLECTION_NAME}' "
                f"not found — creating (dim={VECTOR_SIZE}, metric=COSINE)"
            )
            self.client.create_collection(
                collection_name=COLLECTION_NAME,
                vectors_config=VectorParams(
                    size=VECTOR_SIZE,
                    distance=Distance.COSINE,
                ),
            )
            logger.info(
                f"[QdrantManager._create_collection] "
                f"Collection '{COLLECTION_NAME}' created"
            )
        else:
            logger.info(
                f"[QdrantManager._create_collection] "
                f"Collection '{COLLECTION_NAME}' already exists — skipping create"
            )

    def add_documents(self, documents: list):
        """Embed and store documents in Qdrant."""

        logger.info(
            f"[QdrantManager.add_documents] Uploading {len(documents)} "
            f"documents to collection='{COLLECTION_NAME}'"
        )
        t = time.time()

        result = self.vectorstore.add_documents(documents)

        logger.info(
            f"[QdrantManager.add_documents] Upload complete — "
            f"count={len(documents)}  elapsed={round(time.time()-t, 2)}s"
        )
        return result

    def similarity_search(self, query: str, k: int = 5) -> list:
        """Run a similarity search (no filter)."""

        logger.debug(
            f"[QdrantManager.similarity_search] query='{query[:60]}...'  k={k}"
        )
        t = time.time()

        results = self.vectorstore.similarity_search(query, k=k)

        logger.debug(
            f"[QdrantManager.similarity_search] "
            f"results={len(results)}  elapsed={round(time.time()-t, 3)}s"
        )
        return results

    def get_retriever(self):
        """Return a LangChain retriever object."""
        logger.debug("[QdrantManager.get_retriever] Returning retriever (k=5)")
        return self.vectorstore.as_retriever(search_kwargs={"k": 5})


logger.info("[qdrant_store] Instantiating QdrantManager singleton...")
qdrant_manager = QdrantManager()
logger.info("[qdrant_store] QdrantManager singleton ready")