# *********************************************************
# Medical Management System
# Data validation and serialization
# File: backend/app/validators/pharmacy_validator.py
# *********************************************************

import re
from typing import Any, Dict, Optional

class ValidationError(ValueError):
    """Raised when pharmacy data is invalid."""

class PharmacyValidator:
    """Reusable validation and normalization helpers for pharmacy records."""

    PHONE_PATTERN = re.compile(r"^\+?[0-9][0-9\s().-]{5,19}$")
    EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
    LICENSE_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9-_/]{2,49}$")
    STATUS_VALUES = {"active", "inactive", "suspended", "closed"}

    @staticmethod
    def required_string(value: Any, field_name: str, max_length: int = 255) -> str:
        if not isinstance(value, str):
            raise ValidationError(f"{field_name} must be a string")
        normalized = " ".join(value.split())
        if not normalized:
            raise ValidationError(f"{field_name} is required")
        if len(normalized) > max_length:
            raise ValidationError(f"{field_name} must not exceed {max_length} characters")
        return normalized

    @classmethod
    def validate_name(cls, value: Any) -> str:
        return cls.required_string(value, "name", 150)

    @classmethod
    def validate_address(cls, value: Any) -> str:
        return cls.required_string(value, "address", 500)

    @classmethod
    def validate_phone(cls, value: Any) -> str:
        phone = cls.required_string(value, "phone", 30)
        if not cls.PHONE_PATTERN.fullmatch(phone):
            raise ValidationError("phone must contain 6 to 20 digits and may include separators")
        digits = re.sub(r"\D", "", phone)
        if len(digits) > 20:
            raise ValidationError("phone must not contain more than 20 digits")
        return phone

    @classmethod
    def validate_optional_phone(cls, value: Any) -> Optional[str]:
        if value is None:
            return None
        if isinstance(value, str) and not value.strip():
            return None
        return cls.validate_phone(value)

    @classmethod
    def validate_email(cls, value: Any) -> str:
        email = cls.required_string(value, "email", 254).lower()
        if not cls.EMAIL_PATTERN.fullmatch(email):
            raise ValidationError("email is invalid")
        return email

    @classmethod
    def validate_optional_email(cls, value: Any) -> Optional[str]:
        if value is None:
            return None
        if isinstance(value, str) and not value.strip():
            return None
        return cls.validate_email(value)

    @classmethod
    def validate_license_number(cls, value: Any) -> str:
        license_number = cls.required_string(value, "license_number", 50).upper()
        if not cls.LICENSE_PATTERN.fullmatch(license_number):
            raise ValidationError("license_number must be 3 to 50 alphanumeric characters, dashes, slashes, or underscores")
        return license_number

    @classmethod
    def validate_optional_license_number(cls, value: Any) -> Optional[str]:
        if value is None:
            return None
        if isinstance(value, str) and not value.strip():
            return None
        return cls.validate_license_number(value)

    @classmethod
    def validate_status(cls, value: Any = "active") -> str:
        if not isinstance(value, str):
            raise ValidationError("status must be a string")
        status = value.strip().lower()
        if status not in cls.STATUS_VALUES:
            allowed = ", ".join(sorted(cls.STATUS_VALUES))
            raise ValidationError(f"status must be one of: {allowed}")
        return status

    @classmethod
    def validate_id(cls, value: Any) -> int:
        if isinstance(value, bool):
            raise ValidationError("id must be a positive integer")
        if isinstance(value, int):
            record_id = value
        elif isinstance(value, str) and value.strip().isdigit():
            record_id = int(value.strip())
        else:
            raise ValidationError("id must be a positive integer")
        if record_id <= 0:
            raise ValidationError("id must be a positive integer")
        return record_id

    @classmethod
    def validate_create(cls, data: Dict[str, Any]) -> Dict[str, Any]:
        if not isinstance(data, dict):
            raise ValidationError("pharmacy data must be an object")

        return {
            "name": cls.validate_name(data.get("name")),
            "address": cls.validate_address(data.get("address")),
            "phone": cls.validate_optional_phone(data.get("phone")),
            "email": cls.validate_optional_email(data.get("email")),
            "license_number": cls.validate_optional_license_number(data.get("license_number")),
            "status": cls.validate_status(data.get("status", "active")),
        }

    @classmethod
    def validate_update(cls, data: Dict[str, Any]) -> Dict[str, Any]:
        if not isinstance(data, dict):
            raise ValidationError("pharmacy data must be an object")

        allowed_fields = {"name", "address", "phone", "email", "license_number", "status"}
        unknown_fields = set(data) - allowed_fields
        if unknown_fields:
            fields = ", ".join(sorted(str(field) for field in unknown_fields))
            raise ValidationError(f"unexpected field(s): {fields}")
        if not data:
            raise ValidationError("at least one field is required for update")

        validators = {
            "name": cls.validate_name,
            "address": cls.validate_address,
            "phone": cls.validate_optional_phone,
            "email": cls.validate_optional_email,
            "license_number": cls.validate_optional_license_number,
            "status": cls.validate_status,
        }
        return {field: validators[field](value) for field, value in data.items()}


def validate_pharmacy_create(data: Dict[str, Any]) -> Dict[str, Any]:
    return PharmacyValidator.validate_create(data)


def validate_pharmacy_update(data: Dict[str, Any]) -> Dict[str, Any]:
    return PharmacyValidator.validate_update(data)

