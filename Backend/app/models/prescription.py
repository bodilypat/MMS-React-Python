# *************************************************
# Medical Management System
# SQLAlchemy database entities and relationships
# backend/app/models/prescription.py
# *************************************************

from enum import Enum

from sqlalchemy import (  # type: ignore[import-not-found]
    Column,
    Enum as SqlEnum,
    ForeignKey,
    Integer,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID  # type: ignore[import-not-found]
from sqlalchemy.orm import relationship  # type: ignore[import-not-found]

from .base import Base, TimestampMixin, UUIDMixin


class PrescriptionStatus(str, Enum):
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    EXPIRED = "expired"


class Prescription(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "prescriptions"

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

    appointment_id = Column(
        UUID(as_uuid=True),
        ForeignKey("appointments.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    diagnosis = Column(
        Text,
        nullable=False,
    )

    medications = Column(
        JSONB,
        nullable=False,
    )

    notes = Column(
        Text,
        nullable=True,
    )

    refill_count = Column(
        Integer,
        default=0,
        nullable=False,
    )

    status = Column(
        SqlEnum(PrescriptionStatus),
        nullable=False,
        default=PrescriptionStatus.ACTIVE,
    )

    patient = relationship(
        "Patient",
        back_populates="prescriptions",
    )

    doctor = relationship(
        "Doctor",
        back_populates="prescriptions",
    )

    appointment = relationship(
        "Appointment",
        back_populates="prescriptions",
    )

    def __repr__(self):
        return (
            f"<Prescription("
            f"id={self.id}, "
            f"patient={self.patient_id}, "
            f"doctor={self.doctor_id}, "
            f"status={self.status}"
            f")>"
        )