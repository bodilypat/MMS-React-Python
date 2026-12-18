# Medical Management System 
# Pharmacy handle requests and coordinate operations 
# backend/app/controllers/pharmacy_controller.py

"""Pharmacy request handlers for the Medical Management System."""

from flask import Blueprint, jsonify, request

def _to_dict(value):
	"""Return a JSON-serializable representation of a service result."""
	if value is None or isinstance(value, (dict, list, str, int, float, bool)):
		return value
	if hasattr(value, "to_dict"):
		return value.to_dict()
	return {key: item for key, item in vars(value).items() if not key.startswith("_")}

def create_pharmacy_blueprint(pharmacy_service):
	"""Create pharmacy CRUD routes using the provided service.

	The service is expected to implement ``get_all``, ``get_by_id``,
	``create``, ``update`` and ``delete``.
	"""
	pharmacy_bp = Blueprint("pharmacy", __name__, url_prefix="/pharmacies")

	@pharmacy_bp.get("")
	def list_pharmacies():
		return jsonify(_to_dict(pharmacy_service.get_all())), 200

	@pharmacy_bp.get("/<int:pharmacy_id>")
	def get_pharmacy(pharmacy_id):
		pharmacy = pharmacy_service.get_by_id(pharmacy_id)
		if pharmacy is None:
			return jsonify({"error": "Pharmacy not found"}), 404
		return jsonify(_to_dict(pharmacy)), 200

	@pharmacy_bp.post("")
	def create_pharmacy():
		data = request.get_json(silent=True)
		if not isinstance(data, dict) or not data:
			return jsonify({"error": "A non-empty JSON object is required"}), 400
		try:
			pharmacy = pharmacy_service.create(data)
		except ValueError as exc:
			return jsonify({"error": str(exc)}), 400
		return jsonify(_to_dict(pharmacy)), 201

	@pharmacy_bp.route("/<int:pharmacy_id>", methods=["PUT", "PATCH"])
	def update_pharmacy(pharmacy_id):
		data = request.get_json(silent=True)
		if not isinstance(data, dict) or not data:
			return jsonify({"error": "A non-empty JSON object is required"}), 400
		try:
			pharmacy = pharmacy_service.update(pharmacy_id, data)
		except ValueError as exc:
			return jsonify({"error": str(exc)}), 400
		if pharmacy is None:
			return jsonify({"error": "Pharmacy not found"}), 404
		return jsonify(_to_dict(pharmacy)), 200

	@pharmacy_bp.delete("/<int:pharmacy_id>")
	def delete_pharmacy(pharmacy_id):
		if not pharmacy_service.delete(pharmacy_id):
			return jsonify({"error": "Pharmacy not found"}), 404
		return "", 204

	return pharmacy_bp

