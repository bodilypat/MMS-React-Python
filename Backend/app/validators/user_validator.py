# *********************************************************
# Medical Management System
# Data validation and serialization
# File: backend/app/validators/user_validator.py
# *********************************************************

import re
from typing import Any, Dict, Iterable, Mapping, Optional, Tuple

EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$")
PHONE_PATTERN = re.compile(r"^[+]?[(]?[0-9]{1,4}[)]?(?:[-\s.]?[0-9]){6,14}$")

class ValidationError(ValueError):
    """Raised when a value or user payload fails validation."""

def validate_required(value: Any, field: str) -> Any:
    """Return a value after ensuring it is not empty."""
    if value is None:
        raise ValidationError(f"{field} is required")
    if isinstance(value, str) and not value.strip():
        raise ValidationError(f"{field} is required")
    return value

def validate_string(value: Any, field: str, *, min_length: int = 1,
                    max_length: Optional[int] = None) -> str:
    """Validate and normalize a string field."""
    value = validate_required(value, field)
    if not isinstance(value, str):
        raise ValidationError(f"{field} must be a string")

    value = value.strip()
    if len(value) < min_length:
        raise ValidationError(f"{field} must be at least {min_length} characters")
    if max_length is not None and len(value) > max_length:
        raise ValidationError(f"{field} must not exceed {max_length} characters")
    return value

def validate_email(value: Any, field: str = "email") -> str:
    """Validate and normalize an email address."""
    email = validate_string(value, field, max_length=254).lower()
    if not EMAIL_PATTERN.fullmatch(email):
        raise ValidationError(f"{field} is invalid")
    return email

def validate_phone(value: Any, field: str = "phone") -> str:
    """Validate a phone number while permitting common separators."""
    phone = validate_string(value, field, min_length=7, max_length=25)
    if not PHONE_PATTERN.fullmatch(phone):
        raise ValidationError(f"{field} is invalid")
    return phone

def validate_password(value: Any, *, field: str = "password",
                      min_length: int = 8, max_length: int = 128) -> str:
    """Validate password length and character requirements."""
    password = validate_string(value, field, min_length=min_length,
                               max_length=max_length)
    if not re.search(r"[A-Za-z]", password):
        raise ValidationError(f"{field} must contain a letter")
    if not re.search(r"\d", password):
        raise ValidationError(f"{field} must contain a number")
    return password

def validate_choice(value: Any, choices: Iterable[Any], field: str) -> Any:
    """Ensure a value belongs to a permitted set of choices."""
    validate_required(value, field)
    allowed = tuple(choices)
    if value not in allowed:
        raise ValidationError(f"{field} must be one of: {', '.join(map(str, allowed))}")
    return value

def validate_name(value: Any, field: str = "name") -> str:
    """Validate a person's name."""
    name = validate_string(value, field, min_length=2, max_length=100)
    if not re.fullmatch(r"[A-Za-zÀ-ÖØ-öø-ÿ' .-]+", name):
        raise ValidationError(f"{field} contains invalid characters")
    return name


def validate_user(data: Mapping[str, Any], *, create: bool = True,
                  allowed_roles: Iterable[str] = ("patient", "doctor", "admin")) -> Dict[str, Any]:
    """Validate and normalize a user payload.

    For updates, omit password and required fields that are not being changed.
    """
    if not isinstance(data, Mapping):
        raise ValidationError("user data must be an object")

    errors = {}

    def collect(field: str, validator):
        if field not in data:
            if create:
                errors[field] = f"{field} is required"
            return
        try:
            result[field] = validator(data[field])
        except ValidationError as exc:
            errors[field] = str(exc)

    result: Dict[str, Any] = {}

    collect("email", validate_email)
    collect("password", validate_password)

    for field, label in (("first_name", "first name"), ("last_name", "last name")):
        if field in data:
            try:
                result[field] = validate_name(data[field], label)
            except ValidationError as exc:
                errors[field] = str(exc)
        elif create:
            errors[field] = f"{label} is required"

    if "phone" in data and data["phone"] not in (None, ""):
        try:
            result["phone"] = validate_phone(data["phone"])
        except ValidationError as exc:
            errors["phone"] = str(exc)

    if "role" in data:
        try:
            result["role"] = validate_choice(data["role"], allowed_roles, "role")
        except ValidationError as exc:
            errors["role"] = str(exc)
    elif create:
        errors["role"] = "role is required"

    if "is_active" in data:
        if not isinstance(data["is_active"], bool):
            errors["is_active"] = "is_active must be a boolean"
        else:
            result["is_active"] = data["is_active"]

    if errors:
        raise ValidationError(_format_errors(errors))

    return result

def _format_errors(errors: Mapping[str, str]) -> str:
    return "; ".join(f"{field}: {message}" for field, message in errors.items())
