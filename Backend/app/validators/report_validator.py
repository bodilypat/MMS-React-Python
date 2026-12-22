# *********************************************************
# Medical Management System
# Data validation and serialization
# File: backend/app/validators/report_validator.py
# *********************************************************

from datetime import date, datetime
from typing import Any, Dict, Iterable, Mapping, Optional

class ReportValidationError(ValueError):
    """Raised when report input fails validation."""

class ReportValidator:
    """Reusable validation helpers for report generation requests."""

    REPORT_TYPES = {
        "patient",
        "appointment",
        "billing",
        "inventory",
        "staff",
        "prescription",
        "summary",
    }
    OUTPUT_FORMATS = {"pdf", "csv", "xlsx", "json", "html"}

    @staticmethod
    def validate_required_fields(
        data: Mapping[str, Any], required_fields: Iterable[str]
    ) -> None:
        missing = [field for field in required_fields if field not in data or data[field] in (None, "")]
        if missing:
            raise ReportValidationError(
                "Missing required report field(s): " + ", ".join(missing)
            )

    @staticmethod
    def validate_string(value: Any, field_name: str, max_length: Optional[int] = None) -> str:
        if not isinstance(value, str) or not value.strip():
            raise ReportValidationError(f"{field_name} must be a non-empty string")

        value = value.strip()
        if max_length is not None and len(value) > max_length:
            raise ReportValidationError(f"{field_name} must not exceed {max_length} characters")
        return value

    @staticmethod
    def validate_date(value: Any, field_name: str) -> date:
        if isinstance(value, datetime):
            return value.date()
        if isinstance(value, date):
            return value
        if isinstance(value, str):
            try:
                return date.fromisoformat(value.strip())
            except ValueError:
                raise ReportValidationError(
                    f"{field_name} must be a valid ISO date (YYYY-MM-DD)"
                )

        raise ReportValidationError(f"{field_name} must be a valid ISO date (YYYY-MM-DD)")

    @classmethod
    def validate_report(cls, data: Mapping[str, Any]) -> Dict[str, Any]:
        """Validate and normalize report generation data."""
        if not isinstance(data, Mapping):
            raise ReportValidationError("Report data must be an object")

        cls.validate_required_fields(data, ("report_type", "format"))

        report_type = cls.validate_string(data["report_type"], "report_type").lower()
        output_format = cls.validate_string(data["format"], "format").lower()

        if report_type not in cls.REPORT_TYPES:
            raise ReportValidationError(
                f"report_type must be one of: {', '.join(sorted(cls.REPORT_TYPES))}"
            )
        if output_format not in cls.OUTPUT_FORMATS:
            raise ReportValidationError(
                f"format must be one of: {', '.join(sorted(cls.OUTPUT_FORMATS))}"
            )

        normalized: Dict[str, Any] = dict(data)
        normalized["report_type"] = report_type
        normalized["format"] = output_format

        if "title" in data and data["title"] not in (None, ""):
            normalized["title"] = cls.validate_string(data["title"], "title", 200)

        if "start_date" in data and data["start_date"] not in (None, ""):
            normalized["start_date"] = cls.validate_date(data["start_date"], "start_date")

        if "end_date" in data and data["end_date"] not in (None, ""):
            normalized["end_date"] = cls.validate_date(data["end_date"], "end_date")

        if "start_date" in normalized and "end_date" in normalized:
            if normalized["start_date"] > normalized["end_date"]:
                raise ReportValidationError("start_date cannot be after end_date")

        return normalized


def validate_report(data: Mapping[str, Any]) -> Dict[str, Any]:
    """Convenience function for report generation validation."""
    return ReportValidator.validate_report(data)

