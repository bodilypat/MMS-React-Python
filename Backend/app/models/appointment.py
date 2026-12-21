# *************************************************
# Medical Management System
# SQLAlchemy database entities and relationships
# backend/app/models/appointment.py
# *************************************************

from enum import Enum

from sqlalchemy import Column, DateTime, Enum as SQLAlchemyEnum, ForeignKey, Integer, Text  # pyright: ignore[reportMissingImports]
from sqlalchemy.orm import relationship  # pyright: ignore[reportMissingImports]
from sqlalchemy.sql import func  # pyright: ignore[reportMissingImports]

from app.database import Base  # pyright: ignore[reportMissingImports]

class AppointmentStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class Appointment(Base):
    __tablename__ = "appointments"

    id = Column(Integer, primary_key=True, index=True)
    doctor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    patient_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    date = Column(DateTime(timezone=True), nullable=False, index=True)
    reason = Column(Text, nullable=False)
    status = Column(
        SQLAlchemyEnum(AppointmentStatus, name="appointment_status", native_enum=False),
        nullable=False,
        default=AppointmentStatus.PENDING,
        index=True,
    )
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    doctor = relationship("User", foreign_keys=[doctor_id], back_populates="appointments_as_doctor")
    patient = relationship("User", foreign_keys=[patient_id], back_populates="appointments_as_patient")

    def __repr__(self):
        return (
            f"Appointment(id={self.id!r}, doctor_id={self.doctor_id!r}, "
            f"patient_id={self.patient_id!r}, date={self.date!r}, status={self.status!r})"
        )

    def __str__(self):
        return f"Appointment {self.id} between Dr. {self.doctor_id} and {self.patient_id} on {self.date}"
    
        