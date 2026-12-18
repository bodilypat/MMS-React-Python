# Medical Management System
# Doctor request handling and operations coordination.
# backend/app/controllers/doctor_controller.py

from flask import Blueprint, current_app, jsonify, request


doctor_bp = Blueprint("doctors", __name__, url_prefix="/doctors")


def _service():
	"""Return the doctor service registered by the application."""
	service = current_app.extensions.get("doctor_service")
	if service is None:
		raise RuntimeError("Doctor service is not configured")
	return service


def _error(message, status):
	return jsonify({"error": message}), status


@doctor_bp.get("")
def list_doctors():
	try:
		doctors = _service().list_doctors()
		return jsonify({"doctors": doctors}), 200
	except Exception:
		current_app.logger.exception("Unable to retrieve doctors")
		return _error("Unable to retrieve doctors", 500)


@doctor_bp.post("")
def create_doctor():
	data = request.get_json(silent=True)
	if not isinstance(data, dict):
		return _error("A JSON object is required", 400)
	if not data.get("name") or not data.get("specialty"):
		return _error("Name and specialty are required", 400)

	try:
		doctor = _service().create_doctor(data)
		return jsonify({"doctor": doctor}), 201
	except ValueError as exc:
		return _error(str(exc), 400)
	except Exception:
		current_app.logger.exception("Unable to create doctor")
		return _error("Unable to create doctor", 500)


@doctor_bp.get("/<int:doctor_id>")
def get_doctor(doctor_id):
	try:
		doctor = _service().get_doctor(doctor_id)
		if doctor is None:
			return _error("Doctor not found", 404)
		return jsonify({"doctor": doctor}), 200
	except Exception:
		current_app.logger.exception("Unable to retrieve doctor")
		return _error("Unable to retrieve doctor", 500)


@doctor_bp.patch("/<int:doctor_id>")
def update_doctor(doctor_id):
	data = request.get_json(silent=True)
	if not isinstance(data, dict) or not data:
		return _error("A non-empty JSON object is required", 400)

	try:
		doctor = _service().update_doctor(doctor_id, data)
		if doctor is None:
			return _error("Doctor not found", 404)
		return jsonify({"doctor": doctor}), 200
	except ValueError as exc:
		return _error(str(exc), 400)
	except Exception:
		current_app.logger.exception("Unable to update doctor")
		return _error("Unable to update doctor", 500)


@doctor_bp.delete("/<int:doctor_id>")
def delete_doctor(doctor_id):
	try:
		if not _service().delete_doctor(doctor_id):
			return _error("Doctor not found", 404)
		return "", 204
	except Exception:
		current_app.logger.exception("Unable to delete doctor")
		return _error("Unable to delete doctor", 500)


@doctor_bp.post("/<int:doctor_id>/operations")
def coordinate_operation(doctor_id):
	data = request.get_json(silent=True)
	if not isinstance(data, dict) or not data.get("operation_id"):
		return _error("operation_id is required", 400)

	try:
		result = _service().coordinate_operation(doctor_id, data["operation_id"])
		if result is None:
			return _error("Doctor or operation not found", 404)
		return jsonify({"operation": result}), 200
	except ValueError as exc:
		return _error(str(exc), 400)
	except Exception:
		current_app.logger.exception("Unable to coordinate operation")
		return _error("Unable to coordinate operation", 500)

