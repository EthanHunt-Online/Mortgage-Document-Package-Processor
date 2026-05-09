from pathlib import Path

import fitz
from PIL import Image

from app.core.config import Settings
from app.pipeline.types import PageArtifact


class LocalPageStore:
    def __init__(self, settings: Settings):
        self.root = Path(settings.local_storage_dir)

    def save_page(self, package_id: str, page_number: int, image: Image.Image) -> str:
        package_dir = self.root / package_id / "pages"
        package_dir.mkdir(parents=True, exist_ok=True)
        path = package_dir / f"page-{page_number:04d}.png"
        image.save(path, format="PNG")
        return str(path)


def split_pdf_to_images(
    pdf_bytes: bytes, package_id: str, settings: Settings
) -> list[PageArtifact]:
    store = LocalPageStore(settings)
    document = fitz.open(stream=pdf_bytes, filetype="pdf")
    artifacts: list[PageArtifact] = []
    for index, page in enumerate(document, start=1):
        pixmap = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
        image = Image.frombytes("RGB", [pixmap.width, pixmap.height], pixmap.samples)
        artifacts.append(
            PageArtifact(page_number=index, image_uri=store.save_page(package_id, index, image))
        )
    return artifacts
