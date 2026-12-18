# Medical Management System
# Prescription request handler and operation coordinator
# backend/app/controllers/prescription_controller.py

from flask import Blueprint, jsonify, request  # type: ignore[import-not-found]


prescription_bp = Blueprint("prescriptions", __name__, url_prefix="/prescriptions")


class PrescriptionController:
    """Coordinate prescription HTTP requests and service operations."""

    def __init__(self, service=None):
        if service is not None:
            self.service = service
        else:
            
            from app.services.prescription_service import PrescriptionService

            self.service = PrescriptionService()

    @staticmethod
    def _error(message, status=400):
        return jsonify({"success": False, "error": message}), status

    def create(self):
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return self._error("A JSON request body is required")

        required = ("patient_id", "doctor_id", "medications")
        missing = [field for field in required if field not in data]
        if missing:
            return self._error("Missing required fields: " + ", ".join(missing))

        try:
            prescription = self.service.create_prescription(data)
            return jsonify({"success": True, "data": prescription}), 201
        except (TypeError, ValueError) as exc:
            return self._error(str(exc), 422)
        except Exception as exc:
            return self._error(str(exc), 500)

    def get(self, prescription_id):
        try:
            prescription = self.service.get_prescription(prescription_id)
            if prescription is None:
                return self._error("Prescription not found", 404)
            return jsonify({"success": True, "data": prescription})
        except Exception as exc:
            return self._error(str(exc), 500)

    def list_all(self):
        try:
            patient_id = request.args.get("patient_id", type=int)
            doctor_id = request.args.get("doctor_id", type=int)
            prescriptions = self.service.list_prescriptions(
                patient_id=patient_id,
                doctor_id=doctor_id,
            )
            return jsonify({"success": True, "data": prescriptions})
        except Exception as exc:
            return self._error(str(exc), 500)

    def update(self, prescription_id):
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return self._error("A JSON request body is required")

        try:
            prescription = self.service.update_prescription(prescription_id, data)
            if prescription is None:
                return self._error("Prescription not found", 404)
            return jsonify({"success": True, "data": prescription})
        except (TypeError, ValueError) as exc:
            return self._error(str(exc), 422)
        except Exception as exc:
            return self._error(str(exc), 500)

    def delete(self, prescription_id):
        try:
            deleted = self.service.delete_prescription(prescription_id)
            if not deleted:
                return self._error("Prescription not found", 404)
            return jsonify({"success": True, "message": "Prescription deleted"})
        except Exception as exc:
            return self._error(str(exc), 500)


_controller = PrescriptionController()


@prescription_bp.route("", methods=["POST"])
def create_prescription():
    return _controller.create()


@prescription_bp.route("", methods=["GET"])
def list_prescriptions():
    return _controller.list_all()


@prescription_bp.route("/<int:prescription_id>", methods=["GET"])
def get_prescription(prescription_id):
    return _controller.get(prescription_id)


@prescription_bp.route("/<int:prescription_id>", methods=["PUT", "PATCH"])
def update_prescription(prescription_id):
    return _controller.update(prescription_id)


@prescription_bp.route("/<int:prescription_id>", methods=["DELETE"])
def delete_prescription(prescription_id):
    return _controller.delete(prescription_id)

