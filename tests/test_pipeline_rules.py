from app.pipeline.classify import classify_page_text
from app.pipeline.group_order import group_and_order_pages
from app.pipeline.llm import heuristic_extract
from app.pipeline.types import PageArtifact
from app.pipeline.validate import validate_documents


def test_classify_page_text_identifies_core_mortgage_documents():
    assert classify_page_text("Uniform Residential Loan Application Fannie Mae Form 1003") == "1003"
    assert classify_page_text("2025 W-2 Wage and Tax Statement") == "w2"
    assert classify_page_text("Earnings statement with gross pay and net pay") == "paystub"


def test_group_and_order_uses_detected_page_numbers_before_original_order():
    pages = [
        PageArtifact(page_number=2, image_uri="p2.png", text="Page 1 of 2", label="w2"),
        PageArtifact(page_number=1, image_uri="p1.png", text="Page 2 of 2", label="w2"),
    ]

    chunks = group_and_order_pages(pages)

    assert [page.page_number for page in chunks[0].pages] == [2, 1]


def test_heuristic_extract_returns_surgical_document_fields():
    chunk = group_and_order_pages(
        [
            PageArtifact(
                page_number=1,
                image_uri="p1.png",
                text=(
                    "Borrower: Ada Lovelace\nSSN xxx-xx-1234\n"
                    "Date 04/30/2026\nGross Pay $4,500.00\nBorrower Signature"
                ),
                label="1003",
            )
        ]
    )[0]

    extracted = heuristic_extract(chunk)

    assert extracted["name"] == "Ada Lovelace"
    assert extracted["ssn_tail"] == "1234"
    assert extracted["amounts"] == ["$4,500.00"]
    assert extracted["signature_present"] is True


def test_validate_documents_flags_missing_signature_and_unknown_type():
    chunks = group_and_order_pages(
        [
            PageArtifact(
                page_number=1,
                image_uri="p1.png",
                text="Uniform Residential Loan Application",
                label="1003",
            ),
            PageArtifact(page_number=2, image_uri="p2.png", text="mystery", label="unknown"),
        ]
    )
    for chunk in chunks:
        chunk.extracted = {"signature_present": False}

    failures = validate_documents(chunks)

    assert {failure["reason_code"] for failure in failures} >= {
        "MISSING_SIGNATURE",
        "UNKNOWN_DOCUMENT_TYPE",
    }
