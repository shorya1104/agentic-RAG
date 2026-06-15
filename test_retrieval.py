from vectorstore.qdrant_store import (
    qdrant_manager
)

results = (
    qdrant_manager
    .similarity_search(
        "installation procedure",
        k=5
    )
)

for r in results:

    print("="*80)

    print(
        r.metadata
    )

    print(
        r.page_content[:500]
    )