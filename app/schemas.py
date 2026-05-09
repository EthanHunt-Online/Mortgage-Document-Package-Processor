from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict

from app.models import ExceptionStatus, PackageStatus


class ExceptionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    stage: str
    reason_code: str
    message: str
    payload: dict[str, Any]
    status: ExceptionStatus
    created_at: datetime


class PageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    page_number: int
    image_uri: str
    doc_label: str | None
    detected_page_number: int | None
    perceptual_hash: str | None


class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    label: str
    page_ids: list[str]
    extracted_json: dict[str, Any]


class PackageSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    file_name: str
    status: PackageStatus
    page_count: int
    created_at: datetime
    updated_at: datetime


class PackageDetail(PackageSummary):
    pages: list[PageOut]
    documents: list[DocumentOut]
    exceptions: list[ExceptionOut]
    result_json: dict[str, Any]


class ResolveExceptionIn(BaseModel):
    note: str | None = None
