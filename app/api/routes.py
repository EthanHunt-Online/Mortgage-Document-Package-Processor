from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.config import get_settings
from app.core.database import Base, engine, get_db
from app.models import ExceptionStatus, MortgagePackage, PackageStatus, ProcessingException
from app.schemas import PackageDetail, PackageSummary, ResolveExceptionIn
from app.tasks import process_package_task

router = APIRouter()
DbSession = Annotated[Session, Depends(get_db)]
PdfUpload = Annotated[UploadFile, File(...)]


@router.on_event("startup")
def create_tables() -> None:
    Base.metadata.create_all(bind=engine)


@router.post("/packages", response_model=PackageSummary, status_code=202)
async def ingest_package(file: PdfUpload, db: DbSession) -> MortgagePackage:
    if file.content_type not in {"application/pdf", "application/octet-stream"}:
        raise HTTPException(status_code=400, detail="Only PDF uploads are supported")

    package = MortgagePackage(
        file_name=file.filename or "upload.pdf", status=PackageStatus.received
    )
    db.add(package)
    db.commit()
    db.refresh(package)

    settings = get_settings()
    upload_dir = Path(settings.local_storage_dir) / package.id
    upload_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = upload_dir / "source.pdf"
    pdf_path.write_bytes(await file.read())

    process_package_task.delay(package.id, str(pdf_path))
    return package


@router.get("/packages", response_model=list[PackageSummary])
def list_packages(db: DbSession) -> list[MortgagePackage]:
    statement = select(MortgagePackage).order_by(MortgagePackage.created_at.desc())
    return list(db.scalars(statement).all())


@router.get("/packages/{package_id}", response_model=PackageDetail)
def get_package(package_id: str, db: DbSession) -> MortgagePackage:
    package = db.scalar(
        select(MortgagePackage)
        .where(MortgagePackage.id == package_id)
        .options(
            selectinload(MortgagePackage.pages),
            selectinload(MortgagePackage.documents),
            selectinload(MortgagePackage.exceptions),
        )
    )
    if package is None:
        raise HTTPException(status_code=404, detail="Package not found")
    return package


@router.post("/exceptions/{exception_id}/resolve", response_model=PackageDetail)
def resolve_exception(
    exception_id: str,
    body: ResolveExceptionIn,
    db: DbSession,
) -> MortgagePackage:
    exception = db.get(ProcessingException, exception_id)
    if exception is None:
        raise HTTPException(status_code=404, detail="Exception not found")

    exception.status = ExceptionStatus.resolved
    if body.note:
        exception.payload = {**exception.payload, "resolution_note": body.note}

    package = db.scalar(
        select(MortgagePackage)
        .where(MortgagePackage.id == exception.package_id)
        .options(
            selectinload(MortgagePackage.pages),
            selectinload(MortgagePackage.documents),
            selectinload(MortgagePackage.exceptions),
        )
    )
    if package and all(item.status == ExceptionStatus.resolved for item in package.exceptions):
        package.status = PackageStatus.completed
    db.commit()
    db.refresh(package)
    return package
