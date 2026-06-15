from embeddings.embedding_model import (
    embeddings
)

from models.llm import (
    generate_response
)

from vectorstore.qdrant_store import (
    qdrant_manager
)

print(
    embeddings.embed_query(
        "MQTT"
    )[:5]
)

response = generate_response(
    "What is MQTT?"
)

print(response)

print(
    qdrant_manager.client
    .get_collections()
)

