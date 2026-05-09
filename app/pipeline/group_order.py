import re
from collections import defaultdict

from app.pipeline.types import DocumentChunk, PageArtifact

PAGE_NUMBER_PATTERN = re.compile(r"(?:page|pg)\s+(\d+)\s+(?:of|/)\s+\d+", re.I)


def detect_page_number(text: str) -> int | None:
    match = PAGE_NUMBER_PATTERN.search(text)
    return int(match.group(1)) if match else None


def group_and_order_pages(pages: list[PageArtifact]) -> list[DocumentChunk]:
    grouped: dict[str, list[PageArtifact]] = defaultdict(list)
    for page in pages:
        page.detected_page_number = detect_page_number(page.text)
        grouped[page.label or "unknown"].append(page)

    chunks: list[DocumentChunk] = []
    for label, label_pages in grouped.items():
        ordered = sorted(
            label_pages,
            key=lambda page: (page.detected_page_number or page.page_number, page.page_number),
        )
        chunks.append(DocumentChunk(label=label, pages=ordered))
    return sorted(chunks, key=lambda chunk: min(page.page_number for page in chunk.pages))
