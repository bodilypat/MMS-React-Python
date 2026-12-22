# *********************************************************
# Medical Management System
# Data validation and serialization
# File: backend/app/validators/payment_validator.py
# *********************************************************

"""Reusable validation for payment records and request payloads."""

import re
from collections.abc import Mapping
from decimal import Decimal, InvalidOperation
from typing import Any


PAYMENT_METHODS = frozenset(
	{"cash", "card", "bank_transfer", "mobile_money", "insurance"}
)
PAYMENT_STATUSES = frozenset(
	{"pending", "completed", "failed", "refunded", "cancelled"}
)
_CURRENCY_PATTERN = re.compile(r"^[A-Z]{3}$")
_IDENTIFIER_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/-]{0,127}$")


def validate_amount(value: Any) -> Decimal:
	"""Return a positive monetary amount with at most two decimal places."""
	if isinstance(value, bool) or value is None:
		raise ValueError("amount must be a positive number")
	try:
		amount = Decimal(str(value).strip())
	except (InvalidOperation, ValueError, TypeError):
		raise ValueError("amount must be a valid number") from None

	if not amount.is_finite() or amount <= 0:
		raise ValueError("amount must be a finite number greater than zero")
	if amount.as_tuple().exponent < -2:
		raise ValueError("amount must have no more than two decimal places")
	return amount


def validate_currency(value: Any) -> str:
	"""Validate and normalize a three-letter currency code."""
	if not isinstance(value, str):
		raise ValueError("currency must be a three-letter code")
	currency = value.strip().upper()
	if not _CURRENCY_PATTERN.fullmatch(currency):
		raise ValueError("currency must be a three-letter code, such as USD")
	return currency


def validate_payment_method(value: Any) -> str:
	"""Validate and normalize the payment method."""
	if not isinstance(value, str):
		raise ValueError("payment_method must be a string")
	method = value.strip().lower()
	if method not in PAYMENT_METHODS:
		choices = ", ".join(sorted(PAYMENT_METHODS))
		raise ValueError(f"payment_method must be one of: {choices}")
	return method


def validate_payment_status(value: Any) -> str:
	"""Validate and normalize the payment status."""
	if not isinstance(value, str):
		raise ValueError("status must be a string")
	status = value.strip().lower()
	if status not in PAYMENT_STATUSES:
		choices = ", ".join(sorted(PAYMENT_STATUSES))
		raise ValueError(f"status must be one of: {choices}")
	return status


def validate_payment_identifier(value: Any, field_name: str) -> str:
	"""Validate an optional external/reference identifier."""
	if not isinstance(value, str):
		raise ValueError(f"{field_name} must be a string")
	identifier = value.strip()
	if not _IDENTIFIER_PATTERN.fullmatch(identifier):
		raise ValueError(
			f"{field_name} must be 1-128 characters and contain only "
			"letters, numbers, '.', '_', '/', or '-'"
		)
	return identifier


def validate_payment_payload(data: Mapping[str, Any]) -> dict[str, Any]:
	"""Validate a payment payload and return a normalized copy.

	Required keys are ``amount``, ``currency`` and ``payment_method``.
	``status`` defaults to ``pending``; ``transaction_id`` and ``reference``
	are optional. Unknown keys are preserved so callers can include domain
	fields such as patient or appointment identifiers.
	"""
	if not isinstance(data, Mapping):
		raise ValueError("payment payload must be a mapping")

	result = dict(data)
	for field in ("amount", "currency", "payment_method"):
		if field not in result:
			raise ValueError(f"{field} is required")

	result["amount"] = validate_amount(result["amount"])
	result["currency"] = validate_currency(result["currency"])
	result["payment_method"] = validate_payment_method(result["payment_method"])
	result["status"] = validate_payment_status(result.get("status", "pending"))

	for field in ("transaction_id", "reference"):
		if field in result and result[field] is not None:
			result[field] = validate_payment_identifier(result[field], field)

	return result


__all__ = [
	"PAYMENT_METHODS",
	"PAYMENT_STATUSES",
	"validate_amount",
	"validate_currency",
	"validate_payment_method",
	"validate_payment_status",
	"validate_payment_identifier",
	"validate_payment_payload",
]
