# Medical Management System
# Payment request handling and operation coordination.
# backend/app/controllers/payment_controller.py

from flask import Blueprint, jsonify, request  # pyright: ignore[reportMissingImports]

payment_bp = Blueprint("payments", __name__, url_prefix="/api/payments")

def _payment_service():
    """Create the payment service locally to avoid circular imports."""
    try:
        from app.services.payment_service import PaymentService  # pyright: ignore[reportMissingImports]
    except ModuleNotFoundError:
        from ..services.payment_service import PaymentService  # pyright: ignore[reportMissingImports]

    return PaymentService()


@payment_bp.route("", methods=["POST"])
def create_payment():
    """Create a payment for a medical appointment or invoice."""
    data = request.get_json(silent=True) or {}
    try:
        payment = _payment_service().create(data)
        return jsonify(payment), 201
    except (KeyError, ValueError) as exc:
        return jsonify({"error": str(exc)}), 400


@payment_bp.route("", methods=["GET"])
def list_payments():
    """Return payments, optionally filtered by patient or invoice."""
    filters = {
        "patient_id": request.args.get("patient_id"),
        "invoice_id": request.args.get("invoice_id"),
    }
    payments = _payment_service().list(
        {key: value for key, value in filters.items() if value}
    )
    return jsonify(payments), 200


@payment_bp.route("/<payment_id>", methods=["GET"])
def get_payment(payment_id):
    """Return a payment by its identifier."""
    payment = _payment_service().get(payment_id)
    if not payment:
        return jsonify({"error": "Payment not found"}), 404
    return jsonify(payment), 200


@payment_bp.route("/<payment_id>/process", methods=["POST"])
def process_payment(payment_id):
    """Process a pending payment."""
    try:
        payment = _payment_service().process(
            payment_id, request.get_json(silent=True) or {}
        )
        return jsonify(payment), 200
    except LookupError:
        return jsonify({"error": "Payment not found"}), 404
    except (KeyError, ValueError) as exc:
        return jsonify({"error": str(exc)}), 400


@payment_bp.route("/<payment_id>/refund", methods=["POST"])
def refund_payment(payment_id):
    """Refund a completed payment."""
    try:
        payment = _payment_service().refund(
            payment_id, request.get_json(silent=True) or {}
        )
        return jsonify(payment), 200
    except LookupError:
        return jsonify({"error": "Payment not found"}), 404
    except (KeyError, ValueError) as exc:
        return jsonify({"error": str(exc)}), 400