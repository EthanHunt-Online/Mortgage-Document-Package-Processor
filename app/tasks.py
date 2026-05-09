from celery import Celery

from app.core.config import get_settings
from app.core.database import SessionLocal
from app.pipeline.orchestrator import process_package

settings = get_settings()
celery_app = Celery("mortgage_processor", broker=settings.redis_url, backend=settings.redis_url)


@celery_app.task(name="process_package")
def process_package_task(package_id: str, pdf_path: str) -> None:
    with open(pdf_path, "rb") as file:
        pdf_bytes = file.read()
    db = SessionLocal()
    try:
        process_package(db, package_id, pdf_bytes, settings)
    finally:
        db.close()
