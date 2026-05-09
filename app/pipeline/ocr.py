import io
from pathlib import Path

import pdfplumber
import pytesseract
from PIL import Image

from app.pipeline.types import PageArtifact


def extract_pdf_text_by_page(pdf_bytes: bytes) -> dict[int, str]:
    text_by_page: dict[int, str] = {}
    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        for index, page in enumerate(pdf.pages, start=1):
            text_by_page[index] = page.extract_text() or ""
    return text_by_page


def ocr_page_image(image_uri: str) -> str:
    return pytesseract.image_to_string(Image.open(Path(image_uri)))


def enrich_pages_with_text(pdf_bytes: bytes, pages: list[PageArtifact]) -> list[PageArtifact]:
    selectable_text = extract_pdf_text_by_page(pdf_bytes)
    for page in pages:
        text = selectable_text.get(page.page_number, "").strip()
        page.text = text if text else ocr_page_image(page.image_uri).strip()
    return pages
