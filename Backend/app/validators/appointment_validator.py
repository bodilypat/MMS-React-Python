# ********************************************************
# Medical Management System
# Data validation and serialization
# File: backend/app/validators/appointment_validator.py
# ********************************************************

from datetime import date, time
from typing import Any, Mapping

APPOINTMENT_STATUSES = frozenset(
	{"scheduled", "confirmed", "completed", "cancelled", "no_show"}
)
REQUIRED_FIELDS = frozenset(
	{"patient_id", "doctor_id", "appointment_date", "appointment_time"}
)

def _is_positive_integer(value: Any) -> bool:
	return isinstance(value, int) and not isinstance(value, bool) and value > 0

def _is_iso_date(value: Any) -> bool:
	if not isinstance(value, str):
		return False
	try:
		date.fromisoformat(value)
		return True
	except ValueError:
		return False

def _is_iso_time(value: Any) -> bool:
	if not isinstance(value, str):
		return False
	try:
		time.fromisoformat(value)
		return True
	except ValueError:
		return False

def validate_appointment_data(
	data: Mapping[str, Any], *, partial: bool = False
) -> dict[str, str]:
	"""Return field-specific errors for appointment create or update data.

	Set ``partial=True`` for updates, where required fields may be omitted.
	Date and time values must be ISO strings (``YYYY-MM-DD`` and ``HH:MM``).
	"""
	if not isinstance(data, Mapping):
		return {"data": "Appointment data must be an object."}

	errors: dict[str, str] = {}
	if not partial:
		for field in REQUIRED_FIELDS:
			if field not in data or data[field] is None or data[field] == "":
				errors[field] = "This field is required."

	for field in ("patient_id", "doctor_id"):
		if field in data and not _is_positive_integer(data[field]):
			errors[field] = "Must be a positive integer."

	if "appointment_date" in data and not _is_iso_date(data["appointment_date"]):
		errors["appointment_date"] = "Must be a valid date in YYYY-MM-DD format."

	if "appointment_time" in data and not _is_iso_time(data["appointment_time"]):
		errors["appointment_time"] = "Must be a valid time in HH:MM format."

	if "duration_minutes" in data:
		duration = data["duration_minutes"]
		if not isinstance(duration, int) or isinstance(duration, bool) or not 1 <= duration <= 1440:
			errors["duration_minutes"] = "Must be an integer between 1 and 1440."

	if "status" in data:
		status = data["status"]
		if not isinstance(status, str) or status.lower() not in APPOINTMENT_STATUSES:
			errors["status"] = "Must be one of: " + ", ".join(sorted(APPOINTMENT_STATUSES)) + "."

	if "reason" in data:
		reason = data["reason"]
		if not isinstance(reason, str) or len(reason.strip()) > 500:
			errors["reason"] = "Must be text no longer than 500 characters."

	return errors
