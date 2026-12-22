# *************************************************
# Medical Management System
# Data validation and serialization
# File: backend/app/validators/patient_validator.py
# *************************************************

from datetime import date, datetime
import re
from typing import Any, Mapping


class PatientValidationError(ValueError):
	"""Validation error with a field-to-message mapping in ``errors``."""

	def __init__(self, errors: dict[str, str]) -> None:
		self.errors = errors
		super().__init__("; ".join(f"{field}: {message}" for field, message in errors.items()))


_TEXT_LIMITS = {
	"first_name": 100,
	"last_name": 100,
	"gender": 50,
	"phone": 30,
	"address": 500,
	"emergency_contact_name": 200,
	"emergency_contact_phone": 30,
}
_ALLOWED_FIELDS = set(_TEXT_LIMITS) | {
	"date_of_birth", "email", "blood_type", "allergies", "medical_history"
}
_BLOOD_TYPES = {"A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"}
_EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
_PHONE_RE = re.compile(r"^[+()\d.\-\s]+$")


def validate_patient_data(data: Mapping[str, Any], *, partial: bool = False) -> dict[str, Any]:
	"""Validate and normalize patient input, returning a new dictionary.

	Full validation requires ``first_name``, ``last_name``, and
	``date_of_birth``. Set ``partial=True`` for updates. Invalid input raises
	:class:`PatientValidationError` with errors grouped by field.
	"""
	if not isinstance(data, Mapping):
		raise PatientValidationError({"patient": "must be an object"})

	errors: dict[str, str] = {}
	normalized: dict[str, Any] = {}

	for field in sorted(set(data) - _ALLOWED_FIELDS, key=str):
		errors[str(field)] = "is not a supported patient field"

	if not partial:
		for field in ("first_name", "last_name", "date_of_birth"):
			if field not in data or data[field] is None or data[field] == "":
				errors[field] = "is required"
	elif not data:
		errors["patient"] = "at least one field is required for an update"

	for field, limit in _TEXT_LIMITS.items():
		if field not in data:
			continue
		value = data[field]
		if value is None:
			errors[field] = "cannot be null"
		elif not isinstance(value, str):
			errors[field] = "must be a string"
		else:
			value = value.strip()
			if not value:
				errors[field] = "cannot be empty"
			elif len(value) > limit:
				errors[field] = f"must be at most {limit} characters"
			elif field in {"phone", "emergency_contact_phone"} and not _PHONE_RE.fullmatch(value):
				errors[field] = "contains invalid phone characters"
			else:
				normalized[field] = value

	if "date_of_birth" in data:
		value = data["date_of_birth"]
		try:
			if isinstance(value, datetime):
				parsed_date = value.date()
			elif isinstance(value, date):
				parsed_date = value
			elif isinstance(value, str):
				parsed_date = date.fromisoformat(value.strip())
			else:
				raise ValueError
			if parsed_date > date.today():
				errors["date_of_birth"] = "cannot be in the future"
			else:
				normalized["date_of_birth"] = parsed_date.isoformat()
		except ValueError:
			errors["date_of_birth"] = "must be a valid ISO date (YYYY-MM-DD)"

	if "email" in data:
		value = data["email"]
		if not isinstance(value, str):
			errors["email"] = "must be a string"
		else:
			value = value.strip().lower()
			if len(value) > 254 or not _EMAIL_RE.fullmatch(value):
				errors["email"] = "must be a valid email address"
			else:
				normalized["email"] = value

	if "blood_type" in data:
		value = data["blood_type"]
		if not isinstance(value, str) or value.strip().upper() not in _BLOOD_TYPES:
			errors["blood_type"] = "must be a valid blood type (for example, A+ or O-)"
		else:
			normalized["blood_type"] = value.strip().upper()

	for field in ("allergies", "medical_history"):
		if field in data:
			value = data[field]
			if value is not None and not isinstance(value, (str, list, dict)):
				errors[field] = "must be a string, list, object, or null"
			else:
				normalized[field] = value

	if errors:
		raise PatientValidationError(errors)
	return normalized
