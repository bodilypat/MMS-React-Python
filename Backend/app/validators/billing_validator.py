# *********************************************************
# Medical Management System
# Data validation and serialization
# File: backend/app/validators/billing_validator.py
# *********************************************************

"""Reusable validation helpers for billing and invoice data."""

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Iterable, Mapping, Optional


MONEY_QUANTUM = Decimal("0.01")
VALID_PAYMENT_STATUSES = {"pending", "partial", "paid", "refunded", "cancelled"}
VALID_PAYMENT_METHODS = {"cash", "card", "bank_transfer", "insurance", "mobile_money", "other"}


class BillingValidationError(ValueError):
    """Raised when billing data is missing or invalid."""


def _required(value, field_name: str):
    if value is None or (isinstance(value, str) and not value.strip()):
        raise BillingValidationError(f"{field_name} is required")
    return value


def validate_money(value, field_name: str = "amount", *, allow_zero: bool = True) -> Decimal:
    """Convert an amount to Decimal and enforce a valid monetary value."""
    if isinstance(value, bool) or value is None:
        raise BillingValidationError(f"{field_name} must be a valid amount")

    try:
        amount = value if isinstance(value, Decimal) else Decimal(str(value).strip())
    except (InvalidOperation, AttributeError, TypeError):
        raise BillingValidationError(f"{field_name} must be a valid amount")

    if not amount.is_finite():
        raise BillingValidationError(f"{field_name} must be a finite amount")
    if amount < 0:
        raise BillingValidationError(f"{field_name} cannot be negative")
    if not allow_zero and amount == 0:
        raise BillingValidationError(f"{field_name} must be greater than zero")

    return amount.quantize(MONEY_QUANTUM, rounding=ROUND_HALF_UP)


def validate_billing_items(items: Optional[Iterable[Mapping]]) -> list[dict]:
    """Validate and normalize an invoice's line items."""
    if items is None:
        raise BillingValidationError("billing_items is required")

    if isinstance(items, (str, bytes, Mapping)):
        raise BillingValidationError("billing_items must be a list")

    normalized = []
    try:
        iterator = iter(items)
    except TypeError:
        raise BillingValidationError("billing_items must be a list")

    for index, item in enumerate(iterator):
        prefix = f"billing_items[{index}]"
        if not isinstance(item, Mapping):
            raise BillingValidationError(f"{prefix} must be an object")

        description = _required(item.get("description") or item.get("name"), f"{prefix}.description")
        quantity = item.get("quantity", 1)
        if isinstance(quantity, bool):
            raise BillingValidationError(f"{prefix}.quantity must be a positive number")
        try:
            quantity_decimal = Decimal(str(quantity).strip())
        except (InvalidOperation, AttributeError, TypeError):
            raise BillingValidationError(f"{prefix}.quantity must be a positive number")
        if not quantity_decimal.is_finite() or quantity_decimal <= 0:
            raise BillingValidationError(f"{prefix}.quantity must be a positive number")

        unit_price = validate_money(item.get("unit_price"), f"{prefix}.unit_price")
        normalized.append(
            {
                "description": str(description).strip(),
                "quantity": quantity_decimal,
                "unit_price": unit_price,
                "total": (quantity_decimal * unit_price).quantize(MONEY_QUANTUM, rounding=ROUND_HALF_UP),
            }
        )

    if not normalized:
        raise BillingValidationError("billing_items must contain at least one item")
    return normalized


def calculate_billing_total(items: Iterable[Mapping]) -> Decimal:
    """Calculate the validated subtotal of billing items."""
    normalized = validate_billing_items(items)
    subtotal = sum((item["total"] for item in normalized), Decimal("0.00"))
    return subtotal.quantize(MONEY_QUANTUM, rounding=ROUND_HALF_UP)


def validate_billing_data(data: Mapping) -> dict:
    """Validate and normalize a billing record.

    Returns a new dictionary suitable for serialization or persistence.
    """
    if not isinstance(data, Mapping):
        raise BillingValidationError("billing data must be an object")

    patient_id = _required(data.get("patient_id") or data.get("patientId"), "patient_id")
    items = data.get("billing_items", data.get("items"))
    normalized_items = validate_billing_items(items)

    subtotal = sum((item["total"] for item in normalized_items), Decimal("0.00"))
    discount = validate_money(data.get("discount", 0), "discount")
    tax = validate_money(data.get("tax", 0), "tax")
    insurance_coverage = validate_money(data.get("insurance_coverage", data.get("insurance", 0)), "insurance_coverage")

    if discount > subtotal:
        raise BillingValidationError("discount cannot exceed subtotal")
    if insurance_coverage > subtotal:
        raise BillingValidationError("insurance_coverage cannot exceed subtotal")

    provided_total = data.get("total_amount", data.get("total", None))
    calculated_total = (subtotal - discount - insurance_coverage + tax).quantize(MONEY_QUANTUM, rounding=ROUND_HALF_UP)
    if calculated_total < 0:
        raise BillingValidationError("total_amount cannot be negative")

    if provided_total is not None:
        total_amount = validate_money(provided_total, "total_amount")
        if total_amount != calculated_total:
            raise BillingValidationError(
                f"total_amount must equal calculated total {calculated_total}"
            )
    else:
        total_amount = calculated_total

    amount_paid = validate_money(data.get("amount_paid", data.get("paid_amount", 0)), "amount_paid")
    if amount_paid > total_amount:
        raise BillingValidationError("amount_paid cannot exceed total_amount")

    if "status" in data:
        status = str(data["status"]).strip().lower()
        if status not in VALID_PAYMENT_STATUSES:
            raise BillingValidationError(
                f"status must be one of: {', '.join(sorted(VALID_PAYMENT_STATUSES))}"
            )
    else:
        status = "paid" if amount_paid == total_amount and total_amount > 0 else ("partial" if amount_paid > 0 else "pending")

    method = data.get("payment_method", data.get("method"))
    if method is not None:
        method = str(method).strip().lower()
        if method not in VALID_PAYMENT_METHODS:
            raise BillingValidationError(
                f"payment_method must be one of: {', '.join(sorted(VALID_PAYMENT_METHODS))}"
            )

    return {
        "patient_id": patient_id,
        "appointment_id": data.get("appointment_id", data.get("appointmentId")),
        "billing_items": normalized_items,
        "subtotal": subtotal.quantize(MONEY_QUANTUM, rounding=ROUND_HALF_UP),
        "discount": discount,
        "tax": tax,
        "insurance_coverage": insurance_coverage,
        "total_amount": total_amount,
        "amount_paid": amount_paid,
        "payment_method": method,
        "status": status,
    }


def validate_payment(payment_data: Mapping) -> dict:
    """Validate a payment against a billing total."""
    if not isinstance(payment_data, Mapping):
        raise BillingValidationError("payment data must be an object")

    amount = validate_money(payment_data.get("amount", payment_data.get("amount_paid")), "amount", allow_zero=False)
    method = _required(payment_data.get("payment_method", payment_data.get("method")), "payment_method")
    method = str(method).strip().lower()
    if method not in VALID_PAYMENT_METHODS:
        raise BillingValidationError(f"payment_method must be one of: {', '.join(sorted(VALID_PAYMENT_METHODS))}")

    total_amount = payment_data.get("total_amount")
    if total_amount is not None:
        total = validate_money(total_amount, "total_amount")
        if amount > total:
            raise BillingValidationError("payment amount cannot exceed total_amount")

    return {"amount": amount, "payment_method": method}


# Descriptive aliases for use by application and API layers.
validate_billing_record = validate_billing_data
validate_invoice = validate_billing_data
validate_billing = validate_billing_data
