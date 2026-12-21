# *************************************************
# Medical Management System 
# SQLAlchemy database entities and relationships 
# backend/app/models/doctor.py 
# *************************************************

import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import (  # type: ignore[import-not-found]
    Column,
    String,
    Boolean,
    Integer,
    Numeric,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Index,
)
from sqlalchemy.dialects.postgresql import UUID  # type: ignore[import-not-found]
from sqlalchemy.orm import (  # type: ignore[import-not-found]
    relationship,
)

from .base import Base

# --------------------------------
# Doctor Status
# --------------------------------
class DoctorStatus(str, enum.Enum):

    ACTIVE = "active"
    INACTIVE = "inactive"
    ON_LEAVE = "on_leave"
    SUSPENDED = "suspended"

# --------------------------------
# Doctor Model
# --------------------------------
class Doctor(Base):
    __tablename__ = "doctors"

    # -------------------
    # Primary Key
    # -------------------
    doctor_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True,
    )

    # -----------------------------
    # User Relationship
    # -----------------------------
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey(
            "users.user_id",
            ondelete="CASCADE",
        ),
        unique=True,
        nullable=False,
    )
    user = relationship(
        "User",
        back_populates="doctor",
    )

    # ----------------------------
    # Personal Information
    # ----------------------------
    first_name = Column(
        String(50),
        nullable=False,
    )
    last_name = Column(
        String(50),
        nullable=False,
    )
    email = Column(
        String(255),
        unique=True,
        nullable=True,
        index=True,
    )
    phone_number = Column(
        String(20),
        nullable=True,
    )

    # -------------------------------------
    # Professional Information
    # -------------------------------------
    specialization = Column(
        String(100),
        nullable=False,
        index=True,
    )
    department = Column(
        String(100),
        nullable=True,
        index=True,
    )
    license_number = Column(
        String(100),
        unique=True,
        nullable=False,
        index=True,
    )
    years_of_experience = Column(
        Integer,
        default=0,
        nullable=False,
    )
    consultation_fee = Column(
        Numeric(
            precision=10,
            scale=2,
        ),
        default=0,
        nullable=False,
    )

    # --------------------------------
    # Status
    # --------------------------------
    status = Column(
        Enum(
            DoctorStatus
        ),
        default=DoctorStatus.ACTIVE,
        nullable=False,
    )
    is_available = Column(
        Boolean,
        default=False,
        nullable=False,
    )

    # --------------------------------
    # Profile
    # --------------------------------
    profile_image = Column(
        String(500),
        nullable=True,
    )
    bio = Column(
        String(1000),
        nullable=True,
    )
    joined_at = Column(
        Date,
        nullable=True,
    )

    # --------------------------------
    # Relationships
    # --------------------------------
    appointments = relationship(
        "Appointment",
        back_populates="doctor",
        cascade="all, delete",
    )
    schedules = relationship(
        "DoctorSchedule",
        back_populates="doctor",
        cascade="all, delete",
    )

    # --------------------------------
    # Audit
    # --------------------------------
    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    deleted_at = Column(
        DateTime,
        nullable=True,
    )

    # --------------------------------
    # Indexes
    # --------------------------------
    __table_args__ = (
        Index(
            "idx_doctor_name",
            "first_name",
            "last_name",
        ),
        Index(
            "idx_doctor_specialization",
            "specialization",
        ),
        Index(
            "idx_doctor_department",
            "department",
        ),
    )

    # ---------------------------------
    # Representation
    # ---------------------------------
    def __repr__(self):
        return (
            f"<Doctor "
            f"{self.first_name} "
            f"{self.last_name}>"
        )
