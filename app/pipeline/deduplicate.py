from pathlib import Path

import imagehash
from PIL import Image

from app.pipeline.types import PageArtifact


def hash_page(image_uri: str) -> str:
    return str(imagehash.phash(Image.open(Path(image_uri))))


def hamming_distance(left: str, right: str) -> int:
    return imagehash.hex_to_hash(left) - imagehash.hex_to_hash(right)


def flag_duplicate_pages(pages: list[PageArtifact], threshold: int) -> list[PageArtifact]:
    seen: list[PageArtifact] = []
    for page in pages:
        page.perceptual_hash = hash_page(page.image_uri)
        for candidate in seen:
            if (
                candidate.perceptual_hash
                and hamming_distance(page.perceptual_hash, candidate.perceptual_hash) <= threshold
            ):
                page.duplicate_of = candidate.page_number
                break
        seen.append(page)
    return pages
