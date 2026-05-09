from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class PageArtifact:
    page_number: int
    image_uri: str
    text: str = ""
    label: str | None = None
    detected_page_number: int | None = None
    perceptual_hash: str | None = None
    duplicate_of: int | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class DocumentChunk:
    label: str
    pages: list[PageArtifact]
    extracted: dict[str, Any] = field(default_factory=dict)
