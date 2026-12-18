# Medical Management System
# Billing handles requests and coordinates billing operations.
# backend/app/controllers/billing_controller.py

from flask import Blueprint, jsonify, request  # type: ignore[import-not-found]

from app import db
from app.models.billing import Billing

billing_bp = Blueprint("billing", __name__, url_prefix="/api/billing")


def _serialize(billing):
	"""Return a JSON-safe representation without exposing internal state."""
	if hasattr(billing, "to_dict"):
		return billing.to_dict()

	columns = getattr(getattr(billing, "__table__", None), "columns", ())
	return {column.name: getattr(billing, column.name) for column in columns}


def _get_billing(billing_id):
	return db.session.get(Billing, billing_id)


@billing_bp.get("")
def list_billing_records():
	records = Billing.query.all()
	return jsonify([_serialize(record) for record in records]), 200


@billing_bp.post("")
def create_billing_record():
	payload = request.get_json(silent=True)
	if not isinstance(payload, dict) or not payload:
		return jsonify({"error": "A JSON object with billing details is required."}), 400

	try:
		record = Billing(**payload)
		db.session.add(record)
		db.session.commit()
	except (TypeError, ValueError) as error:
		db.session.rollback()
		return jsonify({"error": str(error)}), 400
	except Exception:
		db.session.rollback()
		return jsonify({"error": "Unable to create billing record."}), 500

	return jsonify(_serialize(record)), 201


@billing_bp.get("/<int:billing_id>")
def get_billing_record(billing_id):
	record = _get_billing(billing_id)
	if record is None:
		return jsonify({"error": "Billing record not found."}), 404
	return jsonify(_serialize(record)), 200


@billing_bp.patch("/<int:billing_id>")
def update_billing_record(billing_id):
	record = _get_billing(billing_id)
	if record is None:
		return jsonify({"error": "Billing record not found."}), 404

	payload = request.get_json(silent=True)
	if not isinstance(payload, dict) or not payload:
		return jsonify({"error": "A JSON object with billing details is required."}), 400

	columns = getattr(getattr(record, "__table__", None), "columns", ())
	allowed_fields = {column.key for column in columns if column.key != "id"}
	invalid_fields = [field for field in payload if field not in allowed_fields]
	if invalid_fields:
		return jsonify({"error": f"Invalid billing field: {invalid_fields[0]}."}), 400

	try:
		for field, value in payload.items():
			setattr(record, field, value)
		db.session.commit()
	except (TypeError, ValueError) as error:
		db.session.rollback()
		return jsonify({"error": str(error)}), 400
	except Exception:
		db.session.rollback()
		return jsonify({"error": "Unable to update billing record."}), 500

	return jsonify(_serialize(record)), 200


@billing_bp.delete("/<int:billing_id>")
def delete_billing_record(billing_id):
	record = _get_billing(billing_id)
	if record is None:
		return jsonify({"error": "Billing record not found."}), 404

	try:
		db.session.delete(record)
		db.session.commit()
	except Exception:
		db.session.rollback()
		return jsonify({"error": "Unable to delete billing record."}), 500

	return "", 204
