from langchain_huggingface import HuggingFaceEmbeddings

embeddings = HuggingFaceEmbeddings(
    model_name="./models_local/embeddings/bge-m3"
)

vector = embeddings.embed_query(
    "What is Industrial IoT?"
)

print(len(vector))