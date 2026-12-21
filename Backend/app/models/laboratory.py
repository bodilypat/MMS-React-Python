# *************************************************
# Medical Management System
# SQLAlchemy database entities and relationships
# backend/app/models/laboratory.py
# *************************************************

from builtins import str
from enum import Enum

from sqlalchemy import (  # pyright: ignore[reportMissingImports]
    Column,
    DateTime,
    Enum as SQLAlchemyEnum,
    ForeignKey,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import UUID  # pyright: ignore[reportMissingImports]
from sqlalchemy.orm import relationship  # pyright: ignore[reportMissingImports]

from .base import Base, TimestampMixin, UUIDMixin


# --------------------
# ENUMS
# --------------------
class LaboratoryTestStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


# ----------------------------
# LABORATORY TEST MODEL
# ----------------------------
class LaboratoryTest(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "laboratory_tests"

    patient_id = Column(
        UUID(as_uuid=True),
        ForeignKey("patients.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    doctor_id = Column(
        UUID(as_uuid=True),
        ForeignKey("doctors.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    test_name = Column(String(255), nullable=False, index=True)
    category = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)

    status = Column(
        SQLAlchemyEnum(
            LaboratoryTestStatus,
            name="laboratory_test_status",
            native_enum=True,
            validate_strings=True,
        ),
        nullable=False,
        default=LaboratoryTestStatus.PENDING,
        server_default=LaboratoryTestStatus.PENDING.value,
        index=True,
    )

    report_file = Column(String(500), nullable=True)

    patient = relationship(
        "Patient",
        back_populates="laboratory_tests",
        passive_deletes=True,
    )
    doctor = relationship(
        "Doctor",
        back_populates="laboratory_tests",
        passive_deletes=True,
    )
    result = relationship(
        "LaboratoryResult",
        back_populates="laboratory_test",
        uselist=False,
        cascade="all, delete-orphan",
        single_parent=True,
        passive_deletes=True,
    )

    def __repr__(self):
        return (
            f"<LaboratoryTest(name={self.test_name}, status={self.status})>"
        )


# -------------------------------
# LABORATORY RESULT MODEL
# -------------------------------
class LaboratoryResult(Base, UUIDMixin):
    __tablename__ = "laboratory_results"

    laboratory_test_id = Column(
        UUID(as_uuid=True),
        ForeignKey("laboratory_tests.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    result_value = Column(Text, nullable=False)
    result_unit = Column(String(50), nullable=True)
    reference_range = Column(String(255), nullable=True)
    remarks = Column(Text, nullable=True)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    laboratory_test = relationship(
        "LaboratoryTest",
        back_populates="result",
        passive_deletes=True,
    )

    def __repr__(self):
        return f"<LaboratoryResult(test={self.laboratory_test_id})>"
    