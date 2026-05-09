import json
import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.core.config import Settings

from app.pipeline.types import DocumentChunk

SSN_TAIL_PATTERN = re.compile(r"(?:ssn|social security)[^0-9]*(?:xxx-?xx-?)?(\d{4})", re.I)
MONEY_PATTERN = re.compile(r"\$\s?\d[\d,]*(?:\.\d{2})?")
DATE_PATTERN = re.compile(r"\b(?:\d{1,2}/\d{1,2}/\d{2,4}|\d{4}-\d{2}-\d{2})\b")
SIGNATURE_PATTERN = re.compile(r"signature|signed by|borrower signature", re.I)
NAME_PATTERN = re.compile(
    r"(?:borrower|employee|applicant)\s*:?\s*([A-Z][A-Za-z ,.'-]{2,80})", re.I
)


def heuristic_extract(chunk: DocumentChunk) -> dict:
    text = "\n".join(page.text for page in chunk.pages)
    name = NAME_PATTERN.search(text)
    ssn_tail = SSN_TAIL_PATTERN.search(text)
    return {
        "label": chunk.label,
        "name": name.group(1).strip() if name else None,
        "dates": DATE_PATTERN.findall(text),
        "ssn_tail": ssn_tail.group(1) if ssn_tail else None,
        "amounts": MONEY_PATTERN.findall(text),
        "signature_present": bool(SIGNATURE_PATTERN.search(text)),
        "extraction_mode": "heuristic",
    }


def llm_extract(chunk: DocumentChunk, settings: "Settings") -> dict:
    if not settings.enable_llm:
        return heuristic_extract(chunk)

    prompt = {
        "task": "Extract mortgage review fields from this single document chunk.",
        "fields": ["name", "date", "ssn_tail", "amounts", "signature_present"],
        "document_type": chunk.label,
        "text": "\n".join(page.text for page in chunk.pages),
    }
    from openai import OpenAI

    client = OpenAI()
    response = client.chat.completions.create(
        model=settings.openai_model,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": "Return compact JSON only. If unknown, use null."},
            {"role": "user", "content": json.dumps(prompt)},
        ],
    )
    return json.loads(response.choices[0].message.content or "{}")
