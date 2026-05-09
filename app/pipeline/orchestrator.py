from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.models import ClassifiedDocument, MortgagePackage, PackagePage, PackageStatus
from app.pipeline.classify import classify_pages
from app.pipeline.deduplicate import flag_duplicate_pages
from app.pipeline.exceptions import record_exception
from app.pipeline.group_order import group_and_order_pages
from app.pipeline.ingest import split_pdf_to_images
from app.pipeline.llm import llm_extract
from app.pipeline.ocr import enrich_pages_with_text
from app.pipeline.validate import validate_documents, validate_duplicates


def process_package(
    db: Session, package_id: str, pdf_bytes: bytes, settings: Settings | None = None
) -> None:
    settings = settings or get_settings()
    package = db.get(MortgagePackage, package_id)
    if package is None:
        raise ValueError(f"Package {package_id} does not exist")

    package.status = PackageStatus.processing
    db.commit()

    try:
        pages = split_pdf_to_images(pdf_bytes, package_id, settings)
        package.page_count = len(pages)
        db.commit()
    except Exception as exc:
        record_exception(db, package_id, "ingest", "PDF_INGEST_FAILED", str(exc))
        package.status = PackageStatus.failed
        db.commit()
        return

    has_exceptions = False

    stages = [
        ("ocr", lambda: enrich_pages_with_text(pdf_bytes, pages)),
        ("classify", lambda: classify_pages(pages)),
        ("deduplicate", lambda: flag_duplicate_pages(pages, settings.duplicate_hash_threshold)),
    ]
    for stage_name, stage in stages:
        try:
            stage()
        except Exception as exc:
            record_exception(db, package_id, stage_name, f"{stage_name.upper()}_FAILED", str(exc))
            has_exceptions = True

    for page in pages:
        db.add(
            PackagePage(
                package_id=package_id,
                page_number=page.page_number,
                image_uri=page.image_uri,
                text=page.text,
                doc_label=page.label,
                detected_page_number=page.detected_page_number,
                perceptual_hash=page.perceptual_hash,
            )
        )
    db.flush()

    chunks = group_and_order_pages(pages)
    for chunk in chunks:
        try:
            chunk.extracted = llm_extract(chunk, settings)
        except Exception as exc:
            record_exception(
                db,
                package_id,
                "llm",
                "LLM_EXTRACTION_FAILED",
                str(exc),
                {"label": chunk.label},
            )
            chunk.extracted = {}
            has_exceptions = True

        db.add(
            ClassifiedDocument(
                package_id=package_id,
                label=chunk.label,
                page_ids=[str(page.page_number) for page in chunk.pages],
                extracted_json=chunk.extracted,
            )
        )

    validation_failures = [*validate_duplicates(pages), *validate_documents(chunks)]
    for failure in validation_failures:
        record_exception(db, package_id, **failure)
    has_exceptions = has_exceptions or bool(validation_failures)

    package.result_json = {
        "documents": [
            {
                "label": chunk.label,
                "pages": [page.page_number for page in chunk.pages],
                "extracted": chunk.extracted,
            }
            for chunk in chunks
        ]
    }
    package.status = PackageStatus.needs_review if has_exceptions else PackageStatus.completed
    db.commit()
