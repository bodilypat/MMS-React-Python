# ********************************************************
# Medical Management System
# Data validation and serialization
# File: backend/app/validators/doctor_validator.py
# ********************************************************

import re
from decimal import Decimal, InvalidOperation
from typing import Any, Dict, Iterable, List, Mapping, Optional, Tuple


class DoctorValidationError(ValueError):
    """Raised when doctor data fails validation."""


class DoctorValidator:
    """Reusable validation and serialization helpers for doctor records."""

    EMAIL_RE = re.compile(r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$")
    PHONE_RE = re.compile(r"^\+?[0-9][0-9 ()-]{6,20}[0-9]$")
    LICENSE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9./ -]{2,49}$")

    _TEXT_FIELDS = (
        "first_name", "last_name", "name", "specialization",
        "specialty", "qualification", "department", "address",
    )

    @staticmethod
    def required(value: Any, field_name: str) -> Any:
        if value is None or (isinstance(value, str) and not value.strip()):
            raise DoctorValidationError(f"{field_name} is required")
        return value

    @classmethod
    def validate_name(cls, value: Any, field_name: str = "name") -> str:
        cls.required(value, field_name)
        if not isinstance(value, str):
            raise DoctorValidationError(f"{field_name} must be a string")
        value = " ".join(value.strip().split())
        if len(value) < 2 or len(value) > 100:
            raise DoctorValidationError(f"{field_name} must be between 2 and 100 characters")
        if not re.fullmatch(r"[\w .,'-]+", value, flags=re.UNICODE):
            raise DoctorValidationError(f"{field_name} contains invalid characters")
        return value

    @classmethod
    def validate_email(cls, value: Any) -> str:
        cls.required(value, "email")
        if not isinstance(value, str):
            raise DoctorValidationError("email must be a string")
        value = value.strip().lower()
        if len(value) > 254 or not cls.EMAIL_RE.fullmatch(value):
            raise DoctorValidationError("email is invalid")
        return value

    @classmethod
    def validate_phone(cls, value: Any, field_name: str = "phone") -> str:
        cls.required(value, field_name)
        if not isinstance(value, str):
            raise DoctorValidationError(f"{field_name} must be a string")
        value = value.strip()
        if not cls.PHONE_RE.fullmatch(value):
            raise DoctorValidationError(f"{field_name} is invalid")
        digits = re.sub(r"\D", "", value)
        if len(digits) < 7 or len(digits) > 15:
            raise DoctorValidationError(f"{field_name} must contain 7 to 15 digits")
        return value

    @classmethod
    def validate_license_number(cls, value: Any) -> str:
        cls.required(value, "license_number")
        if not isinstance(value, str):
            raise DoctorValidationError("license_number must be a string")
        value = " ".join(value.strip().split()).upper()
        if not cls.LICENSE_RE.fullmatch(value):
            raise DoctorValidationError("license_number is invalid")
        return value

    @classmethod
    def validate_specialization(cls, value: Any) -> str:
        cls.required(value, "specialization")
        if not isinstance(value, str):
            raise DoctorValidationError("specialization must be a string")
        value = " ".join(value.strip().split())
        if len(value) < 2 or len(value) > 100:
            raise DoctorValidationError("specialization must be between 2 and 100 characters")
        return value

    @staticmethod
    def validate_experience(value: Any) -> int:
        if value is None:
            return 0
        if isinstance(value, bool):
            raise DoctorValidationError("experience_years must be an integer")
        try:
            result = int(value)
        except (TypeError, ValueError, OverflowError):
            raise DoctorValidationError("experience_years must be an integer")
        if isinstance(value, float) and not value.is_integer():
            raise DoctorValidationError("experience_years must be an integer")
        if isinstance(value, str) and str(result) != value.strip():
            raise DoctorValidationError("experience_years must be an integer")
        if result < 0 or result > 70:
            raise DoctorValidationError("experience_years must be between 0 and 70")
        return result

    @classmethod
    def validate_consultation_fee(cls, value: Any) -> Optional[Decimal]:
        if value is None or (isinstance(value, str) and not value.strip()):
            return None
        if isinstance(value, bool):
            raise DoctorValidationError("consultation_fee must be a positive number")
        try:
            fee = Decimal(str(value).strip())
        except (InvalidOperation, TypeError, ValueError):
            raise DoctorValidationError("consultation_fee must be a positive number")
        if not fee.is_finite() or fee <= 0 or fee > Decimal("100000"):
            raise DoctorValidationError("consultation_fee must be greater than 0 and at most 100000")
        return fee.quantize(Decimal("0.01"))

    @classmethod
    def validate(cls, data: Mapping[str, Any], *, partial: bool = False) -> Dict[str, Any]:
        if not isinstance(data, Mapping):
            raise DoctorValidationError("doctor data must be a mapping")

        clean = dict(data)
        errors: Dict[str, List[str]] = {}

        def apply(field: str, validator):
            if field not in clean:
                if not partial:
                    errors.setdefault(field, []).append(f"{field} is required")
                return
            try:
                clean[field] = validator(clean[field])
            except DoctorValidationError as exc:
                errors.setdefault(field, []).append(str(exc))

        if not partial:
            for field in ("first_name", "last_name", "email", "phone", "license_number", "specialization"):
                cls.required(clean.get(field), field)

        if "first_name" in clean:
            apply("first_name", lambda v: cls.validate_name(v, "first_name"))
        if "last_name" in clean:
            apply("last_name", lambda v: cls.validate_name(v, "last_name"))
        if "name" in clean:
            apply("name", cls.validate_name)
        if "email" in clean:
            apply("email", cls.validate_email)
        if "phone" in clean:
            apply("phone", cls.validate_phone)
        if "license_number" in clean:
            apply("license_number", cls.validate_license_number)
        if "specialization" in clean:
            apply("specialization", cls.validate_specialization)
        if "specialty" in clean:
            apply("specialty", cls.validate_specialization)
        if "experience_years" in clean:
            apply("experience_years", cls.validate_experience)
        if "consultation_fee" in clean:
            apply("consultation_fee", cls.validate_consultation_fee)

        if "is_available" in clean:
            if not isinstance(clean["is_available"], bool):
                errors.setdefault("is_available", []).append("is_available must be a boolean")

        if errors:
            raise DoctorValidationError("Doctor validation failed: " + "; ".join(
                f"{field}: {', '.join(messages)}" for field, messages in errors.items()
            ))
        return clean

    @classmethod
    def validate_data(cls, data: Mapping[str, Any], *, partial: bool = False) -> Dict[str, Any]:
        return cls.validate(data, partial=partial)

    @classmethod
    def serialize(cls, doctor: Mapping[str, Any]) -> Dict[str, Any]:
        """Validate and return a JSON-compatible doctor dictionary."""
        clean = cls.validate(doctor)
        result = dict(clean)
        for key, value in result.items():
            if isinstance(value, Decimal):
                result[key] = format(value, "f")
        return result


validate_doctor = DoctorValidator.validate
validate_doctor_data = DoctorValidator.validate_data
serialize_doctor = DoctorValidator.serialize

__all__ = [
    "DoctorValidationError",
    "DoctorValidator",
    "validate_doctor",
    "validate_doctor_data",
    "serialize_doctor",
]
