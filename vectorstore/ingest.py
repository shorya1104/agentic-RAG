from langchain_qdrant import QdrantVectorStore

from embeddings.embedding_model import (
    embeddings
)

from qdrant_client import QdrantClient

client = QdrantClient(
    host="localhost",
    port=6333
)

vector_store = QdrantVectorStore(
    client=client,
    collection_name="documents",
    embedding=embeddings
)

from langchain_core.documents import Document

docs = [

    Document(
        page_content="MQTT is a lightweight messaging protocol."
    ),

    Document(
        page_content="Industrial IoT uses MQTT extensively."
    )

]

vector_store.add_documents(docs)

print("Inserted")