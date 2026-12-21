# *************************************************
# Medical Management System
# SQLAlchemy database entities and relationships
# File: backend/app/models/report.py
# *************************************************

from enum import Enum
from sqlalchemy import (  # type: ignore[import-not-found]
    Column,
    DateTime,
    Enum as SQLAlchemyEnum,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import UUID  # type: ignore[import-not-found]
from sqlalchemy.orm import relationship  # type: ignore[import-not-found]

from .base import Base, UUIDMixin

# ------------------------------------
# ENUMS
# ------------------------------------
class ReportType(str, Enum):
    DASHBOARD = "dashboard"
    PATIENT = "patients"
    APPOINTMENT = "appointments"
    BILLING = "billing"
    LABORATORY = "laboratory"
    PHARMACY = "pharmacy"

class ReportFormat(str, Enum):
    PDF = "pdf"
    EXCEL = "excel"
    CSV = "csv"

class ReportStatus(str, Enum):
    GENERATED = "generated"
    PROCESSING = "processing"
    FAILED = "failed"

# ------------------------------------
# REPORT MODEL
# ------------------------------------
class Report(Base, UUIDMixin):
    __tablename__ = "reports"

    # User who generated the report
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    # Report information
    report_type = Column(
        SQLAlchemyEnum(ReportType, name="report_type", validate_strings=True),
        nullable=False,
        index=True,
    )
    report_format = Column(
        SQLAlchemyEnum(ReportFormat, name="report_format", validate_strings=True),
        nullable=False,
    )
    status = Column(
        SQLAlchemyEnum(ReportStatus, name="report_status", validate_strings=True),
        nullable=False,
        default=ReportStatus.PROCESSING,
        server_default=ReportStatus.PROCESSING.value,
    )
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    # Date filters
    start_date = Column(DateTime(timezone=True), nullable=True)
    end_date = Column(DateTime(timezone=True), nullable=True)
    # File information
    file_name = Column(String(255), nullable=True)
    file_path = Column(String(500), nullable=True)
    download_count = Column(
        Integer,
        nullable=False,
        default=0,
        server_default="0",
    )
    # Audit fields
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
    # Relationship
    user = relationship(
        "User",
        back_populates="reports",
        passive_deletes=True,
    )
    def __repr__(self):
        return (
            f"<Report(id={self.id}, "
            f"type={self.report_type}, "
            f"format={self.report_format})>"
        )
    