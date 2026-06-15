from ingestion.docling_loader import (
    convert_to_markdown
)

from chunking.hybrid_chunker import (
    hybrid_chunk
)

markdown = (
    convert_to_markdown(
        "data/sample.pdf"
    )
)

chunks = hybrid_chunk(
    markdown,
    "sample.pdf"
)

print(
    f"Chunks: {len(chunks)}"
)

for chunk in chunks[:5]:

    print("=" * 80)

    print(
        chunk.metadata
    )

    print(
        chunk.page_content[:500]
    )