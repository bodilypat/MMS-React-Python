# Medical Management System
# Laboratory request handling and operation coordination
# backend/app/controllers/laboratory_controller.py

"""HTTP controller for laboratory records and test workflows.

The controller keeps transport concerns (validation and responses) separate
from the laboratory service, which owns the business rules.
"""

from typing import Any, Mapping, Optional

from flask import Blueprint, jsonify, request


laboratory_bp = Blueprint("laboratory", __name__, url_prefix="/laboratories")


class LaboratoryController:
    """Coordinate laboratory requests with a laboratory service."""

    def __init__(self, service: Any) -> None:
        self.service = service

    @staticmethod
    def _payload() -> Mapping[str, Any]:
        data = request.get_json(silent=True)
        return data if isinstance(data, dict) else {}

    def list_laboratories(self):
        try:
            laboratories = self.service.list_all()
            return jsonify({"success": True, "data": laboratories}), 200
        except Exception as exc:
            return jsonify({"success": False, "message": str(exc)}), 500

    def get_laboratory(self, laboratory_id: int):
        try:
            laboratory = self.service.get_by_id(laboratory_id)
            if laboratory is None:
                return jsonify({"success": False, "message": "Laboratory not found"}), 404
            return jsonify({"success": True, "data": laboratory}), 200
        except Exception as exc:
            return jsonify({"success": False, "message": str(exc)}), 500

    def create_laboratory(self):
        payload = self._payload()
        if not payload:
            return jsonify({"success": False, "message": "Request body is required"}), 400

        try:
            laboratory = self.service.create(payload)
            return jsonify({"success": True, "data": laboratory}), 201
        except ValueError as exc:
            return jsonify({"success": False, "message": str(exc)}), 400
        except Exception as exc:
            return jsonify({"success": False, "message": str(exc)}), 500

    def update_laboratory(self, laboratory_id: int):
        payload = self._payload()
        if not payload:
            return jsonify({"success": False, "message": "Request body is required"}), 400

        try:
            laboratory = self.service.update(laboratory_id, payload)
            if laboratory is None:
                return jsonify({"success": False, "message": "Laboratory not found"}), 404
            return jsonify({"success": True, "data": laboratory}), 200
        except ValueError as exc:
            return jsonify({"success": False, "message": str(exc)}), 400
        except Exception as exc:
            return jsonify({"success": False, "message": str(exc)}), 500

    def delete_laboratory(self, laboratory_id: int):
        try:
            deleted = self.service.delete(laboratory_id)
            if not deleted:
                return jsonify({"success": False, "message": "Laboratory not found"}), 404
            return jsonify({"success": True, "message": "Laboratory deleted"}), 200
        except Exception as exc:
            return jsonify({"success": False, "message": str(exc)}), 500

    def get_test_results(self, laboratory_id: int):
        try:
            results = self.service.get_test_results(laboratory_id)
            return jsonify({"success": True, "data": results}), 200
        except Exception as exc:
            return jsonify({"success": False, "message": str(exc)}), 500

    def create_test_result(self, laboratory_id: int):
        payload = self._payload()
        if not payload:
            return jsonify({"success": False, "message": "Request body is required"}), 400

        try:
            result = self.service.create_test_result(laboratory_id, payload)
            return jsonify({"success": True, "data": result}), 201
        except ValueError as exc:
            return jsonify({"success": False, "message": str(exc)}), 400
        except Exception as exc:
            return jsonify({"success": False, "message": str(exc)}), 500


_controller: Optional[LaboratoryController] = None


def register_laboratory_controller(service: Any) -> Blueprint:
    """Register laboratory routes using the supplied service."""
    global _controller
    _controller = LaboratoryController(service)

    laboratory_bp.add_url_rule("", view_func=_controller.list_laboratories,
                               methods=["GET"])
    laboratory_bp.add_url_rule("", view_func=_controller.create_laboratory,
                               methods=["POST"])
    laboratory_bp.add_url_rule("/<int:laboratory_id>",
                               view_func=_controller.get_laboratory,
                               methods=["GET"])
    laboratory_bp.add_url_rule("/<int:laboratory_id>",
                               view_func=_controller.update_laboratory,
                               methods=["PUT", "PATCH"])
    laboratory_bp.add_url_rule("/<int:laboratory_id>",
                               view_func=_controller.delete_laboratory,
                               methods=["DELETE"])
    laboratory_bp.add_url_rule("/<int:laboratory_id>/test-results",
                               view_func=_controller.get_test_results,
                               methods=["GET"])
    laboratory_bp.add_url_rule("/<int:laboratory_id>/test-results",
                               view_func=_controller.create_test_result,
                               methods=["POST"])

    return laboratory_bp


@laboratory_bp.route("/health", methods=["GET"])
def laboratory_health():
    """Return the laboratory module health status."""
    return jsonify({"success": True, "status": "healthy"}), 200

