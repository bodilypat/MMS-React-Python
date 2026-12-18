# Medical Management System
# Patient handle requests and coordinate operations 
# backend/app/controllers/patient_controller.py

"""Patient request handlers for the Medical Management System."""

from flask import Blueprint, jsonify, request

def create_patient_blueprint(patient_service):
	"""Register CRUD routes using an injected patient service.

	The service must implement ``list_patients``, ``get_patient``,
	``create_patient``, ``update_patient``, and ``delete_patient``.
	"""
	blueprint = Blueprint("patients", __name__, url_prefix="/patients")

	@blueprint.get("")
	def list_patients():
		return jsonify(patient_service.list_patients()), 200

	@blueprint.get("/<int:patient_id>")
	def get_patient(patient_id):
		patient = patient_service.get_patient(patient_id)
		if patient is None:
			return jsonify({"error": "Patient not found"}), 404
		return jsonify(patient), 200

	@blueprint.post("")
	def create_patient():
		data = request.get_json(silent=True)
		if not isinstance(data, dict) or not data:
			return jsonify({"error": "A non-empty JSON object is required"}), 400
		patient = patient_service.create_patient(data)
		return jsonify(patient), 201

	@blueprint.put("/<int:patient_id>")
	def update_patient(patient_id):
		data = request.get_json(silent=True)
		if not isinstance(data, dict) or not data:
			return jsonify({"error": "A non-empty JSON object is required"}), 400
		patient = patient_service.update_patient(patient_id, data)
		if patient is None:
			return jsonify({"error": "Patient not found"}), 404
		return jsonify(patient), 200

	@blueprint.delete("/<int:patient_id>")
	def delete_patient(patient_id):
		if not patient_service.delete_patient(patient_id):
			return jsonify({"error": "Patient not found"}), 404
		return "", 204

	return blueprint
