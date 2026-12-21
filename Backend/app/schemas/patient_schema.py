# *************************************************
# Medical Management System
# Data validation and serialization
# File: backend/app/schemas/patient_schema.py
# *************************************************

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, validator  # pyright: ignore[reportMissingImports]

try:
    from pydantic import ConfigDict  # pyright: ignore[reportMissingImports]
except ImportError:
    ConfigDict = None

class PatientSchemaBase(BaseModel):
    """Shared Pydantic configuration and normalization for patient models."""

    if ConfigDict is not None:
        model_config = ConfigDict(from_attributes=True, extra="forbid")
    else:
        class Config:
            orm_mode = True
            extra = "forbid"

    @validator("first_name", "last_name", "gender", pre=True)
    def validate_required_text(cls, value, field):
        if value is None:
            return value
        if not isinstance(value, str):
            return value

        value = value.strip()
        if not value:
            raise ValueError(f"{field.name} cannot be blank")
        return value

    @validator("date_of_birth")
    def validate_date_of_birth(cls, value):
        if value is not None and value > date.today():
            raise ValueError("date_of_birth cannot be in the future")
        return value

#---------------------------------------
# Patient Base Schema (shared fields)
#---------------------------------------
class PatientBase(PatientSchemaBase):
    first_name: str
    last_name: str
    gender: str
    date_of_birth: date
    email: EmailStr
    phone_number: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    country: Optional[str] = None
    blood_group: Optional[str] = None
    allergies: Optional[str] = None
    medical_conditions: Optional[str] = None
    emergency_contact_info: Optional[str] = None
    assigned_doctor_id: Optional[int] = None
    next_appointment: Optional[datetime] = None
    insurance_provider: Optional[str] = None
    insurance_policy_number: Optional[str] = None
    is_active: bool = True
    is_deleted: bool = False

#---------------------------------------
# Patient Create Schema
#---------------------------------------
class PatientCreate(PatientBase):
    user_id: Optional[int] = None

#---------------------------------------
# Patient Update Schema details
#---------------------------------------
class PatientUpdate(PatientSchemaBase):
    """All fields are optional so PATCH-style updates can be partial."""

    first_name: Optional[str] = None
    last_name: Optional[str] = None
    gender: Optional[str] = None
    date_of_birth: Optional[date] = None
    email: Optional[EmailStr] = None
    phone_number: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    country: Optional[str] = None
    blood_group: Optional[str] = None
    allergies: Optional[str] = None
    emergency_contact_info: Optional[str] = None
    medical_conditions: Optional[str] = None
    assigned_doctor_id: Optional[int] = None
    next_appointment: Optional[datetime] = None
    insurance_provider: Optional[str] = None
    insurance_policy_number: Optional[str] = None
    is_active: Optional[bool] = None
    is_deleted: Optional[bool] = None
    user_id: Optional[int] = None

#---------------------------------------
# Patient Response Schema patient info
#---------------------------------------
class PatientResponse(PatientBase):
    id: int
    user_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime


