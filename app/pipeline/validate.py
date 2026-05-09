from app.pipeline.types import DocumentChunk, PageArtifact

EXPECTED_PAGE_COUNTS = {
    "1003": range(4, 7),
    "w2": range(1, 3),
    "paystub": range(1, 4),
    "bank_statement": range(2, 12),
    "closing_disclosure": range(5, 7),
}

REQUIRES_SIGNATURE = {"1003", "closing_disclosure"}


def validate_documents(chunks: list[DocumentChunk]) -> list[dict]:
    failures: list[dict] = []
    for chunk in chunks:
        expected = EXPECTED_PAGE_COUNTS.get(chunk.label)
        if expected and len(chunk.pages) not in expected:
            failures.append(
                {
                    "stage": "validate",
                    "reason_code": "UNEXPECTED_PAGE_COUNT",
                    "message": (
                        f"{chunk.label} has {len(chunk.pages)} page(s); "
                        f"expected {expected.start}-{expected.stop - 1}."
                    ),
                    "payload": {"label": chunk.label, "page_count": len(chunk.pages)},
                }
            )
        if chunk.label in REQUIRES_SIGNATURE and not chunk.extracted.get("signature_present"):
            failures.append(
                {
                    "stage": "validate",
                    "reason_code": "MISSING_SIGNATURE",
                    "message": f"{chunk.label} does not show a signature indicator.",
                    "payload": {"label": chunk.label},
                }
            )
        if chunk.label == "unknown":
            failures.append(
                {
                    "stage": "classify",
                    "reason_code": "UNKNOWN_DOCUMENT_TYPE",
                    "message": "One or more pages could not be classified.",
                    "payload": {"pages": [page.page_number for page in chunk.pages]},
                }
            )
    return failures


def validate_duplicates(pages: list[PageArtifact]) -> list[dict]:
    return [
        {
            "stage": "deduplicate",
            "reason_code": "DUPLICATE_PAGE",
            "message": f"Page {page.page_number} appears to duplicate page {page.duplicate_of}.",
            "payload": {"page_number": page.page_number, "duplicate_of": page.duplicate_of},
        }
        for page in pages
        if page.duplicate_of is not None
    ]
