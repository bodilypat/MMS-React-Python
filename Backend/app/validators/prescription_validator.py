# *********************************************************
# Medical Management System
# Data validation and serialization
# File: backend/app/validators/prescription_validator.py
# *********************************************************

"""Reusable validation helpers for prescription payloads."""

from datetime import date
import re
from typing import Any, Mapping

_TEXT_FIELDS = ("medication_name", "dosage", "frequency")
_OPTIONAL_TEXT_FIELDS = ("route", "duration", "instructions")
_IDENTIFIER_FIELDS = ("patient_id", "doctor_id")
_DATE_FIELDS = ("start_date", "end_date")

def _validate_text(value: Any, field: str, *, required: bool = True) -> str | None:
	if value is None or (isinstance(value, str) and not value.strip()):
		if required:
			raise ValueError(f"{field} is required")
		return None
	if not isinstance(value, str):
		raise ValueError(f"{field} must be a string")
	value = value.strip()
	if len(value) > 500:
		raise ValueError(f"{field} must be 500 characters or fewer")
	return value

def _validate_identifier(value: Any, field: str) -> int | str:
	if isinstance(value, bool) or value is None:
		raise ValueError(f"{field} is required and must be a positive identifier")
	if isinstance(value, int):
		if value <= 0:
			raise ValueError(f"{field} must be a positive identifier")
		return value
	if isinstance(value, str):
		value = value.strip()
		if value and len(value) <= 128:
			return value
	raise ValueError(f"{field} must be a positive integer or non-empty string")

def _validate_date(value: Any, field: str) -> str:
	if isinstance(value, date):
		return value.isoformat()
	if not isinstance(value, str):
		raise ValueError(f"{field} must be a date in YYYY-MM-DD format")
	value = value.strip()
	if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
		raise ValueError(f"{field} must be a date in YYYY-MM-DD format")
	try:
		date.fromisoformat(value)
	except ValueError as exc:
		raise ValueError(f"{field} must be a valid calendar date") from exc
	return value

def validate_prescription_data(
	data: Mapping[str, Any], *, partial: bool = False
) -> dict[str, Any]:
	"""Validate and normalize a prescription mapping.

	Full payloads require patient, doctor, medication, dosage, and frequency.
	Set ``partial=True`` for updates; only supplied fields are validated.
	Unknown fields are preserved so callers can use model-specific attributes.
	"""
	if not isinstance(data, Mapping):
		raise ValueError("Prescription data must be an object")

	result = dict(data)
	required_fields = set() if partial else {
		*_IDENTIFIER_FIELDS,
		*_TEXT_FIELDS,
	}

	for field in _IDENTIFIER_FIELDS:
		if field in data or field in required_fields:
			result[field] = _validate_identifier(data.get(field), field)

	for field in _TEXT_FIELDS:
		if field in data or field in required_fields:
			result[field] = _validate_text(data.get(field), field)

	for field in _OPTIONAL_TEXT_FIELDS:
		if field in data:
			result[field] = _validate_text(data[field], field, required=False)

	for field in _DATE_FIELDS:
		if field in data and data[field] is not None:
			result[field] = _validate_date(data[field], field)

	if result.get("start_date") and result.get("end_date"):
		if date.fromisoformat(result["end_date"]) < date.fromisoformat(result["start_date"]):
			raise ValueError("end_date cannot be earlier than start_date")

	if "quantity" in data:
		quantity = data["quantity"]
		if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
			raise ValueError("quantity must be a positive integer")
		result["quantity"] = quantity

	if "refills" in data:
		refills = data["refills"]
		if isinstance(refills, bool) or not isinstance(refills, int) or refills < 0:
			raise ValueError("refills must be a non-negative integer")
		result["refills"] = refills

	return result
