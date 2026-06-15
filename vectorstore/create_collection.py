from qdrant_client import QdrantClient
from qdrant_client.models import Distance
from qdrant_client.models import VectorParams

client = QdrantClient(
    host="localhost",
    port=6333
)

COLLECTION_NAME = "documents"

collections = client.get_collections()

existing = [
    c.name
    for c in collections.collections
]

if COLLECTION_NAME not in existing:

    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(
            size=1024,
            distance=Distance.COSINE
        )
    )

print("Collection ready")