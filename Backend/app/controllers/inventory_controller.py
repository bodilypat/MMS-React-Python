# Medical Management System
# Inventory request handling and operation coordination
# backend/app/controllers/inventory_controller.py

from flask import Blueprint, jsonify, request


inventory_bp = Blueprint("inventory", __name__, url_prefix="/inventory")


class InventoryController:
    """Coordinate HTTP inventory requests with the inventory service."""

    def __init__(self, inventory_service=None):
        if inventory_service is None:
            from app.services.inventory_service import InventoryService

            inventory_service = InventoryService()
        self.inventory_service = inventory_service

    def list_inventory(self):
        data = self.inventory_service.get_all()
        return jsonify(data), 200

    def get_inventory(self, item_id):
        item = self.inventory_service.get_by_id(item_id)
        if not item:
            return jsonify({"error": "Inventory item not found"}), 404
        return jsonify(item), 200

    def create_inventory(self):
        payload = request.get_json(silent=True) or {}
        if not payload:
            return jsonify({"error": "Request body is required"}), 400

        try:
            item = self.inventory_service.create(payload)
            return jsonify(item), 201
        except (KeyError, TypeError, ValueError) as exc:
            return jsonify({"error": str(exc)}), 400

    def update_inventory(self, item_id):
        payload = request.get_json(silent=True) or {}
        if not payload:
            return jsonify({"error": "Request body is required"}), 400

        try:
            item = self.inventory_service.update(item_id, payload)
            if not item:
                return jsonify({"error": "Inventory item not found"}), 404
            return jsonify(item), 200
        except (KeyError, TypeError, ValueError) as exc:
            return jsonify({"error": str(exc)}), 400

    def delete_inventory(self, item_id):
        deleted = self.inventory_service.delete(item_id)
        if not deleted:
            return jsonify({"error": "Inventory item not found"}), 404
        return jsonify({"message": "Inventory item deleted successfully"}), 200

    def list_low_stock(self):
        threshold = request.args.get("threshold", type=int)
        data = self.inventory_service.get_low_stock(threshold)
        return jsonify(data), 200


_controller = InventoryController()


@inventory_bp.route("", methods=["GET"])
def list_inventory():
    return _controller.list_inventory()


@inventory_bp.route("/<item_id>", methods=["GET"])
def get_inventory(item_id):
    return _controller.get_inventory(item_id)


@inventory_bp.route("", methods=["POST"])
def create_inventory():
    return _controller.create_inventory()


@inventory_bp.route("/<item_id>", methods=["PUT", "PATCH"])
def update_inventory(item_id):
    return _controller.update_inventory(item_id)


@inventory_bp.route("/<item_id>", methods=["DELETE"])
def delete_inventory(item_id):
    return _controller.delete_inventory(item_id)


@inventory_bp.route("/low-stock", methods=["GET"])
def list_low_stock():
    return _controller.list_low_stock()
