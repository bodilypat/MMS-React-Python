# *************************************************
# Medical Management System
# SQLAlchemy database entities and relationships
# backend/app/models/pharmacy.py
# *************************************************

from enum import Enum
from sqlalchemy import (  # pyright: ignore[reportMissingImports]
    Column,
    Date,
    DateTime,
    Enum as SqlEnum,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    func,
)

from sqlalchemy.dialects.postgresql import UUID  # pyright: ignore[reportMissingImports]
from sqlalchemy.orm import relationship  # pyright: ignore[reportMissingImports]
from .base import Base, TimestampMixin, UUIDMixin
# ----------------
# ENUM
# ----------------
class MedicineStatus(str, Enum):
    ACTIVE = "active"
    OUT_OF_STOCK = "out_of_stock"
    DISCONTINUED = "discontinued"
    EXPIRED = "expired"

# ----------------
# MEDICINE
# ----------------
class Medicine(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "medicines"
    name = Column(
        String(255),
        nullable=False,
        index=True,
    )
    generic_name = Column(
        String(255),
        nullable=True,
    )
    category = Column(
        String(100),
        nullable=False,
        index=True,
    )
    manufacturer = Column(
        String(255),
        nullable=False,
    )
    batch_number = Column(
        String(100),
        nullable=False,
        unique=True,
    )
    unit = Column(
        String(50),
        nullable=False,
    )
    quantity = Column(
        Integer,
        nullable=False,
        default=0,
    )
    minimum_stock = Column(
        Integer,
        nullable=False,
        default=10,
    )
    unit_price = Column(
        Numeric(10, 2),
        nullable=False,
    )
    expiry_date = Column(
        Date,
        nullable=False,
    )
    status = Column(
        SqlEnum(MedicineStatus),
        default=MedicineStatus.ACTIVE,
        nullable=False,
    )
    dispensing_history = relationship(
        "DispensingHistory",
        back_populates="medicine",
        cascade="all, delete-orphan",
    )
    @property
    def is_expired(self):
        from datetime import date
        return self.expiry_date < date.today()
    def __repr__(self):
        return (
            f"<Medicine("
            f"name={self.name}, "
            f"quantity={self.quantity}"
            f")>"
        )

# -----------------------
# DISPENSING HISTORY
# -----------------------
class DispensingHistory(Base, UUIDMixin):
    __tablename__ = "dispensing_history"
    medicine_id = Column(
        UUID(as_uuid=True),
        ForeignKey("medicines.id"),
        nullable=False,
        index=True,
    )
    patient_id = Column(
        UUID(as_uuid=True),
        ForeignKey("patients.id"),
        nullable=False,
        index=True,
    )
    prescription_id = Column(
        UUID(as_uuid=True),
        ForeignKey("prescriptions.id"),
        nullable=False,
        index=True,
    )
    dispensed_by = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False,
    )
    quantity = Column(
        Integer,
        nullable=False,
    )
    remarks = Column(
        Text,
        nullable=True,
    )
    created_at = Column(
        DateTime,
        nullable=False,
        server_default=func.now(),
    )
    medicine = relationship(
        "Medicine",
        back_populates="dispensing_history",
    )
    patient = relationship(
        "Patient",
    )
    prescription = relationship(
        "Prescription",
    )
    pharmacist = relationship(
        "User",
    )
    def __repr__(self):
        return (
            f"<DispensingHistory("
            f"medicine={self.medicine_id}, "
            f"quantity={self.quantity}"
            f")>"
        )
    
    