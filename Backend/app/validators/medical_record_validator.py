# *********************************************************
# Medical Management System
# Data validation and serialization
# File: backend/app/validators/medical_record_validator.py
# *********************************************************

import re
from datetime import date, datetime
from typing import Any, Dict, Iterable, Mapping, Optional

class MedicalRecordValidationError(ValueError):
    """Raised when a medical record is invalid."""

    def __init__(self, errors: Iterable[str]):
        self.errors = list(errors)
        super().__init__("; ".join(self.errors))

class MedicalRecordValidator:
    """Reusable validation rules for medical record payloads."""

    REQUIRED_FIELDS = ("patient_id", "diagnosis")
    TEXT_FIELDS = ("diagnosis", "treatment", "notes", "symptoms", "record_type")
    DATE_FIELDS = ("visit_date", "record_date", "date")

    @staticmethod
    def _field_label(field: str) -> str:
        return field.replace("_", " ").strip().title()

    @staticmethod
    def validate_required_string(value: Any, field_name: str) -> Optional[str]:
        if value is None or not isinstance(value, str) or not value.strip():
            return f"{field_name} is required"
        return None

    @staticmethod
    def validate_id(value: Any, field_name: str) -> Optional[str]:
        if value is None or isinstance(value, bool):
            return f"{field_name} must be a valid identifier"
        if isinstance(value, int):
            return None if value > 0 else f"{field_name} must be greater than 0"
        if isinstance(value, str):
            return None if value.strip() else f"{field_name} must be a valid identifier"
        return f"{field_name} must be a valid identifier"

    @staticmethod
    def validate_date(value: Any, field_name: str = "Date") -> Optional[str]:
        if value is None or value == "":
            return f"{field_name} is required"
        if isinstance(value, (datetime, date)):
            return None
        if isinstance(value, str):
            text = value.strip()
            try:
                # date.fromisoformat accepts ISO dates and datetime.fromisoformat
                # accepts ISO 8601 date-times.
                datetime.fromisoformat(text.replace("Z", "+00:00"))
                return None
            except ValueError:
                try:
                    date.fromisoformat(text)
                    return None
                except ValueError:
                    pass
        return f"{field_name} must be a valid ISO date or date-time"

    @classmethod
    def validate(cls, record: Any) -> Dict[str, Any]:
        """Return {'valid': bool, 'errors': list}."""
        if not isinstance(record, Mapping):
            return {"valid": False, "errors": ["Medical record must be an object"]}

        errors = []

        for field in cls.REQUIRED_FIELDS:
            if field not in record or record.get(field) is None:
                label = cls._field_label(field)
                errors.append(f"{label} is required")

        if record.get("patient_id") is not None:
            error = cls.validate_id(record["patient_id"], "Patient ID")
            if error:
                errors.append(error)

        if record.get("doctor_id") is not None:
            error = cls.validate_id(record["doctor_id"], "Doctor ID")
            if error:
                errors.append(error)

        for field in cls.TEXT_FIELDS:
            value = record.get(field)
            if value is not None:
                if not isinstance(value, str):
                    errors.append(f"{cls._field_label(field)} must be text")
                elif len(value.strip()) > 5000:
                    errors.append(f"{cls._field_label(field)} must be 5000 characters or fewer")

        if record.get("diagnosis") is not None:
            error = cls.validate_required_string(record["diagnosis"], "Diagnosis")
            if error:
                errors.append(error)

        if record.get("record_type") is not None:
            record_type = record["record_type"]
            if isinstance(record_type, str):
                record_type = record_type.strip().lower()
                if record_type and not re.fullmatch(r"[a-z][a-z0-9_-]*", record_type):
                    errors.append("Record Type contains invalid characters")

        for field in cls.DATE_FIELDS:
            if field in record and record.get(field) not in (None, ""):
                error = cls.validate_date(record[field], cls._field_label(field))
                if error:
                    errors.append(error)

        return {"valid": not errors, "errors": errors}

    @classmethod
    def is_valid(cls, record: Any) -> bool:
        return bool(cls.validate(record)["valid"])

    @classmethod
    def validate_or_raise(cls, record: Any) -> Dict[str, Any]:
        result = cls.validate(record)
        if not result["valid"]:
            raise MedicalRecordValidationError(result["errors"])
        return record

def validate_required_string(value: Any, field_name: str) -> Optional[str]:
    return MedicalRecordValidator.validate_required_string(value, field_name)

def validate_medical_record(record: Any) -> Dict[str, Any]:
    """Validate a record and return a result with 'valid' and 'errors'."""
    return MedicalRecordValidator.validate(record)

def validate_medical_record_or_raise(record: Any) -> Dict[str, Any]:
    return MedicalRecordValidator.validate_or_raise(record)

__all__ = [
    "MedicalRecordValidationError",
    "MedicalRecordValidator",
    "validate_required_string",
    "validate_medical_record",
    "validate_medical_record_or_raise",
]
