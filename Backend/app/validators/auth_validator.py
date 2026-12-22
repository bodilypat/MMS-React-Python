# *********************************************************
# Medical Management System
# Data validation and serialization
# File: backend/app/validators/auth_validator.py
# *********************************************************

"""Reusable validation helpers for authentication request data."""

import re
from collections.abc import Mapping
from typing import Any


_EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
_MAX_EMAIL_LENGTH = 254
_MAX_PASSWORD_LENGTH = 128
_MIN_PASSWORD_LENGTH = 8
_MAX_NAME_LENGTH = 100


class AuthValidationError(ValueError):
	"""Validation error containing field-specific messages."""

	def __init__(self, errors: Mapping[str, str]) -> None:
		self.errors = dict(errors)
		super().__init__("; ".join(f"{field}: {message}" for field, message in self.errors.items()))


def validate_email(value: Any) -> str:
	"""Return a normalized email address or raise ``ValueError``."""
	if not isinstance(value, str):
		raise ValueError("must be a string")
	email = value.strip().lower()
	if len(email) > _MAX_EMAIL_LENGTH or not _EMAIL_RE.fullmatch(email):
		raise ValueError("must be a valid email address")
	return email


def validate_password(value: Any) -> str:
	"""Validate password length without altering the password."""
	if not isinstance(value, str):
		raise ValueError("must be a string")
	if not _MIN_PASSWORD_LENGTH <= len(value) <= _MAX_PASSWORD_LENGTH:
		raise ValueError(
			f"must be between {_MIN_PASSWORD_LENGTH} and {_MAX_PASSWORD_LENGTH} characters"
		)
	return value


def validate_login_payload(payload: Any) -> dict[str, str]:
	"""Validate and normalize the email/password fields of a login payload."""
	if not isinstance(payload, Mapping):
		raise AuthValidationError({"payload": "must be an object"})

	result: dict[str, str] = {}
	errors: dict[str, str] = {}
	for field, validator in (("email", validate_email), ("password", validate_password)):
		try:
			result[field] = validator(payload.get(field))
		except ValueError as exc:
			errors[field] = str(exc)
	if errors:
		raise AuthValidationError(errors)
	return result


def validate_registration_payload(payload: Any) -> dict[str, str]:
	"""Validate registration credentials and an optional full name.

	If ``confirm_password`` is supplied, it must match ``password``. The
	confirmation value is not included in the returned normalized payload.
	"""
	if not isinstance(payload, Mapping):
		raise AuthValidationError({"payload": "must be an object"})

	result: dict[str, str] = {}
	errors: dict[str, str] = {}
	for field, validator in (("email", validate_email), ("password", validate_password)):
		try:
			result[field] = validator(payload.get(field))
		except ValueError as exc:
			errors[field] = str(exc)

	if "full_name" in payload:
		full_name = payload["full_name"]
		if not isinstance(full_name, str) or not full_name.strip():
			errors["full_name"] = "must be a non-empty string"
		elif len(full_name.strip()) > _MAX_NAME_LENGTH:
			errors["full_name"] = f"must be at most {_MAX_NAME_LENGTH} characters"
		else:
			result["full_name"] = full_name.strip()

	if "confirm_password" in payload:
		confirmation = payload["confirm_password"]
		if not isinstance(confirmation, str):
			errors["confirm_password"] = "must be a string"
		elif "password" in result and confirmation != result["password"]:
			errors["confirm_password"] = "does not match password"

	if errors:
		raise AuthValidationError(errors)
	return result
