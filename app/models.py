import uuid
from datetime import datetime
from enum import StrEnum
from typing import Any

from sqlalchemy import JSON, DateTime, Enum, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class PackageStatus(StrEnum):
    received = "received"
    processing = "processing"
    needs_review = "needs_review"
    completed = "completed"
    failed = "failed"


class ExceptionStatus(StrEnum):
    open = "open"
    resolved = "resolved"


class MortgagePackage(Base):
    __tablename__ = "mortgage_packages"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    file_name: Mapped[str] = mapped_column(String(255))
    status: Mapped[PackageStatus] = mapped_column(
        Enum(PackageStatus), default=PackageStatus.received
    )
    page_count: Mapped[int] = mapped_column(Integer, default=0)
    result_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    pages: Mapped[list["PackagePage"]] = relationship(
        back_populates="package", cascade="all, delete-orphan"
    )
    documents: Mapped[list["ClassifiedDocument"]] = relationship(
        back_populates="package", cascade="all, delete-orphan"
    )
    exceptions: Mapped[list["ProcessingException"]] = relationship(
        back_populates="package", cascade="all, delete-orphan"
    )


class PackagePage(Base):
    __tablename__ = "package_pages"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    package_id: Mapped[str] = mapped_column(ForeignKey("mortgage_packages.id", ondelete="CASCADE"))
    page_number: Mapped[int] = mapped_column(Integer)
    image_uri: Mapped[str] = mapped_column(String(512))
    text: Mapped[str] = mapped_column(Text, default="")
    doc_label: Mapped[str | None] = mapped_column(String(64), nullable=True)
    detected_page_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    perceptual_hash: Mapped[str | None] = mapped_column(String(32), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    package: Mapped[MortgagePackage] = relationship(back_populates="pages")


class ClassifiedDocument(Base):
    __tablename__ = "classified_documents"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    package_id: Mapped[str] = mapped_column(ForeignKey("mortgage_packages.id", ondelete="CASCADE"))
    label: Mapped[str] = mapped_column(String(64))
    page_ids: Mapped[list[str]] = mapped_column(JSON, default=list)
    extracted_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    package: Mapped[MortgagePackage] = relationship(back_populates="documents")


class ProcessingException(Base):
    __tablename__ = "processing_exceptions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    package_id: Mapped[str] = mapped_column(ForeignKey("mortgage_packages.id", ondelete="CASCADE"))
    stage: Mapped[str] = mapped_column(String(64))
    reason_code: Mapped[str] = mapped_column(String(96))
    message: Mapped[str] = mapped_column(Text)
    payload: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    status: Mapped[ExceptionStatus] = mapped_column(
        Enum(ExceptionStatus), default=ExceptionStatus.open
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    package: Mapped[MortgagePackage] = relationship(back_populates="exceptions")
