# **************************************************
# Medical Management System 
# SQLAlchemy database entities and relationships 
# backend/app/models/patient.py
# **************************************************

from datetime import datetime, timezone
from sqlalchemy import (  # type: ignore[import-not-found]
    Boolean,
    CheckConstraint,
    Column,
    Date,
    DateTime,
    Index,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import relationship  # type: ignore[import-not-found]
from .base import Base

class Patient(Base):
    """Patient demographic, medical, contact, and status information."""

    __tablename__ = "patients"
    __table_args__ = (
        CheckConstraint("length(first_name) > 0", name="ck_patient_first_name"),
        CheckConstraint("length(last_name) > 0", name="ck_patient_last_name"),
        CheckConstraint("length(phone) >= 7", name="ck_patient_phone"),
    )

    # ----------------------------
    # Primary Key
    # ----------------------------
    id = Column(Integer, primary_key=True, index=True)

    # ----------------------------
    # Personal Information
    # ----------------------------
    first_name = Column(String(50), nullable=False, index=True)
    last_name = Column(String(50), nullable=False, index=True)
    gender = Column(String(20), nullable=False)
    date_of_birth = Column(Date, nullable=False)

    # -------------------------------
    # Contact Information
    # -------------------------------
    email = Column(String(255), unique=True, nullable=False, index=True)
    phone = Column(String(20), unique=True, nullable=False, index=True)
    address = Column(Text, nullable=True)

    # --------------------------------
    # Medical Information
    # --------------------------------
    blood_group = Column(String(5), nullable=True, index=True)
    allergies = Column(Text, nullable=True)
    medical_history = Column(Text, nullable=True)
    emergency_contact = Column(String(100), nullable=True)

    # ------------------------------------
    # Profile and Status
    # ------------------------------------
    avatar = Column(String(500), nullable=True)
    is_active = Column(
        Boolean,
        default=True,
        server_default="1",
        nullable=False,
    )

    # ------------------------------------
    # Audit Fields
    # ------------------------------------
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
        nullable=False,
    )
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
        nullable=False,
    )

    # ----------------------------------
    # Relationships
    # ----------------------------------
    appointments = relationship(
        "Appointment",
        back_populates="patient",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    prescriptions = relationship(
        "Prescription",
        back_populates="patient",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    laboratory_reports = relationship(
        "Laboratory",
        back_populates="patient",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    invoices = relationship(
        "Billing",
        back_populates="patient",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    @property
    def full_name(self) -> str:
        """Return the patient's display name."""
        return f"{self.first_name} {self.last_name}".strip()

    def __repr__(self) -> str:
        return f"<Patient id={self.id} name={self.full_name}>"


# ----------------------------
# Database Indexes
# ----------------------------
Index(
    "idx_patient_name",
    Patient.first_name,
    Patient.last_name,
)
Index(
    "idx_patient_contact",
    Patient.email,
    Patient.phone,
)
