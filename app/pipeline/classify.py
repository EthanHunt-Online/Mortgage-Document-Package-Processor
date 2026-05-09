import re

from app.pipeline.types import PageArtifact

LABEL_RULES: list[tuple[str, re.Pattern[str]]] = [
    ("1003", re.compile(r"uniform residential loan application|fannie mae form 1003", re.I)),
    ("w2", re.compile(r"\bw-?2\b|wage and tax statement", re.I)),
    ("paystub", re.compile(r"pay\s*stub|earnings statement|net pay|gross pay", re.I)),
    ("bank_statement", re.compile(r"account summary|beginning balance|ending balance", re.I)),
    ("credit_report", re.compile(r"credit report|fico|tradeline", re.I)),
    ("closing_disclosure", re.compile(r"closing disclosure|loan costs|cash to close", re.I)),
]


def classify_page_text(text: str) -> str:
    for label, pattern in LABEL_RULES:
        if pattern.search(text):
            return label
    return "unknown"


def classify_pages(pages: list[PageArtifact]) -> list[PageArtifact]:
    for page in pages:
        page.label = classify_page_text(page.text)
    return pages
