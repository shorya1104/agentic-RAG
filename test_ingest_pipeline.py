from pipeline.ingest_pipeline import (
    ingest_document
)

count = ingest_document(
    "data/sample.pdf"
)

print(
    f"Inserted {count} chunks"
)