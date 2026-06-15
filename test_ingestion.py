from ingestion.file_classifier import (
    classify_file
)

from ingestion.docling_loader import (
    convert_to_markdown
)

file_path = (
    "data/sample.pdf"
)

file_type = (
    classify_file(
        file_path
    )
)

print(
    "TYPE:",
    file_type
)

markdown = (
    convert_to_markdown(
        file_path
    )
)

print(
    markdown[:1000]
)