# *************************************************
# Medical Management System
# Data validation and serialization
# File: backend/app/schemas/appointment_schema.py
# *************************************************

from datetime import datetime
from typing import Optional

try:
    from pydantic import BaseModel, Field, validator  # pyright: ignore[reportMissingImports]
except ImportError:
    from pydantic.v1 import BaseModel, Field, validator  # pyright: ignore[reportMissingImports]

try:
    from ..core.constants import AppointmentStatus  # pyright: ignore[reportMissingImports]
except ImportError:
    from app.core.constants import AppointmentStatus  # pyright: ignore[reportMissingImports]

def _validate_future_datetime(value: Optional[datetime]) -> Optional[datetime]:
    """Validate appointment times while supporting timezone-aware values."""
    if value is None:
        return value

    now = datetime.now(value.tzinfo) if value.tzinfo is not None else datetime.now()
    if value < now:
        raise ValueError("Appointment date must be in the future")
    return value

def _clean_optional_text(value: Optional[str]) -> Optional[str]:
    """Remove accidental surrounding whitespace and convert empty text to None."""
    if value is None:
        return None
    value = value.strip()
    return value or None

#-----------------------------------------------
# Base Appointment Schema (Shared Fields)
#-----------------------------------------------
class AppointmentBase(BaseModel):
    doctor_id: int = Field(..., gt=0, description="ID of the doctor")
    appointment_date: datetime = Field(..., description="Date and time of the appointment")
    description: Optional[str] = Field(None, max_length=1000, description="Description of the appointment")
    status: AppointmentStatus = Field(AppointmentStatus.SCHEDULED, description="Status of the appointment")
    reason: Optional[str] = Field(None, max_length=500, description="Reason for the appointment")
    notes: Optional[str] = Field(None, max_length=2000, description="Additional notes for the appointment")

    _clean_description = validator("description", allow_reuse=True)(_clean_optional_text)
    _clean_reason = validator("reason", allow_reuse=True)(_clean_optional_text)
    _clean_notes = validator("notes", allow_reuse=True)(_clean_optional_text)

#-----------------------------------------------
# Appointment Creation Schema (Patient -> Create)
#-----------------------------------------------
class AppointmentCreate(AppointmentBase):
    patient_id: int = Field(..., gt=0, description="ID of the patient")

    @validator("appointment_date")
    def validate_appointment_date(cls, value):
        return _validate_future_datetime(value)

#-----------------------------------------------------------
# Appointment Update Schema (Patient -> Reschedule / Cancel)
#-----------------------------------------------------------
class AppointmentUpdate(BaseModel):
    appointment_date: Optional[datetime] = Field(None, description="New date and time of the appointment")
    status: Optional[AppointmentStatus] = Field(None, description="Updated status of the appointment")
    reason: Optional[str] = Field(None, max_length=500, description="Updated reason for the appointment")
    notes: Optional[str] = Field(None, max_length=2000, description="Updated notes for the appointment")

    _clean_reason = validator("reason", allow_reuse=True)(_clean_optional_text)
    _clean_notes = validator("notes", allow_reuse=True)(_clean_optional_text)

    @validator("appointment_date")
    def validate_appointment_date(cls, value):
        return _validate_future_datetime(value)

#------------------------------------------------------------
# Appointment Status Update (Doctor)
#------------------------------------------------------------
class AppointmentStatusUpdate(BaseModel):
    status: AppointmentStatus = Field(..., description="Updated status of the appointment")
    notes: Optional[str] = Field(None, max_length=2000, description="Notes regarding the status update")

    _clean_notes = validator("notes", allow_reuse=True)(_clean_optional_text)

#------------------------------------------------------------
# Appointment Response Schema (API Output)
#------------------------------------------------------------
class AppointmentResponse(AppointmentBase):
    id: int = Field(..., gt=0, description="ID of the appointment")
    patient_id: int = Field(..., gt=0, description="ID of the patient")
    created_at: datetime = Field(..., description="Timestamp when the appointment was created")
    updated_at: datetime = Field(..., description="Timestamp when the appointment was last updated")

    class Config:
        orm_mode = True
        from_attributes = True
        use_enum_values = False

        