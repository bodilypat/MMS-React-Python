# *********************************************************
# Medical Management System
# Data validation and serialization
# File: backend/app/validators/inventory_validator.py
# *********************************************************

from datetime import date
from math import isfinite
from typing import Any, Mapping

REQUIRED_FIELDS = {"name", "sku", "quantity", "unit_price"}
ALLOWED_FIELDS = REQUIRED_FIELDS | {
	"category", "reorder_level", "expiry_date"
}

def _validate_text(value: Any, field: str, *, required: bool = False) -> str | None:
	if value is None and not required:
		return None
	if not isinstance(value, str) or not value.strip():
		raise ValueError(f"{field} must be a non-empty string")
	return value.strip()

def _validate_number(value: Any, field: str, *, integer: bool = False) -> int | float:
	if isinstance(value, bool) or not isinstance(value, (int, float)):
		raise ValueError(f"{field} must be a number")
	if not isfinite(value) or value < 0:
		raise ValueError(f"{field} must be finite and non-negative")
	if integer and not isinstance(value, int):
		raise ValueError(f"{field} must be an integer")
	return value

def validate_inventory_item(
	data: Mapping[str, Any], *, partial: bool = False
) -> dict[str, Any]:
	"""Validate and normalize inventory fields. Set partial=True for updates."""
	if not isinstance(data, Mapping):
		raise ValueError("Inventory data must be a mapping")

	unknown = set(data) - ALLOWED_FIELDS
	if unknown:
		raise ValueError(f"Unknown field(s): {', '.join(sorted(unknown))}")
	missing = REQUIRED_FIELDS - set(data)
	if missing and not partial:
		raise ValueError(f"Missing required field(s): {', '.join(sorted(missing))}")

	result: dict[str, Any] = {}
	for field in ("name", "sku", "category"):
		if field in data:
			result[field] = _validate_text(
				data[field], field, required=field in REQUIRED_FIELDS
			)

	for field in ("quantity", "reorder_level"):
		if field in data:
			result[field] = _validate_number(data[field], field, integer=True)
	if "unit_price" in data:
		result["unit_price"] = _validate_number(data["unit_price"], "unit_price")

	if "expiry_date" in data:
		value = data["expiry_date"]
		if value is None or value == "":
			result["expiry_date"] = None
		elif isinstance(value, date):
			result["expiry_date"] = value.isoformat()
		elif isinstance(value, str):
			try:
				result["expiry_date"] = date.fromisoformat(value.strip()).isoformat()
			except ValueError as exc:
				raise ValueError("expiry_date must be an ISO-8601 date") from exc
		else:
			raise ValueError("expiry_date must be an ISO-8601 date")

	return result
