# 1. Install the client
# pip install qdrant-client

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

# 2. Connect to the local instance
client = QdrantClient(url="http://localhost:6333")

# 3. Create a test collection
client.create_collection(
    collection_name="my_local_collection",
    vectors_config=VectorParams(size=4, distance=Distance.COSINE),
)

print(client.get_collections())
