# Medical Management System
# Handle requests and coordinate operations 
# backend/app/controllers/auth_controller.py


"""Authentication controller for the Medical Management System.
Coordinates HTTP authentication requests and delegates persistence and
password verification to the application models/services.
"""

from functools import wraps

from flask import Blueprint, jsonify, request, session  # pyright: ignore[reportMissingImports]

from app.extensions import db  # pyright: ignore[reportMissingImports]
from app.models.user import User  # pyright: ignore[reportMissingImports]


auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def login_required(view):
    """Protect an endpoint by requiring an authenticated session."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        user_id = session.get("user_id")
        if not user_id:
            return jsonify({"success": False, "message": "Authentication required"}), 401

        user = db.session.get(User, user_id)
        if not user:
            session.clear()
            return jsonify({"success": False, "message": "User not found"}), 401

        if hasattr(user, "is_active") and not user.is_active:
            return jsonify({"success": False, "message": "Account is inactive"}), 403

        return view(user, *args, **kwargs)

    return wrapped


def _json_payload():
    """Return JSON object data, or an empty object for invalid JSON."""

    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


@auth_bp.post("/register")
def register():
    """Register a new system user."""
    data = _json_payload()
    required = ("name", "email", "password")
    missing = [field for field in required if not str(data.get(field, "")).strip()]

    if missing:
        return jsonify({
            "success": False,
            "message": "Missing required fields",
            "fields": missing,
        }), 400

    email = str(data["email"]).strip().lower()
    if User.query.filter_by(email=email).first():
        return jsonify({"success": False, "message": "Email is already registered"}), 409

    password = str(data["password"])
    if len(password) < 8:
        return jsonify({
            "success": False,
            "message": "Password must be at least 8 characters long",
        }), 400

    user = User(
        name=str(data["name"]).strip(),
        email=email,
        password=password,
        role=data.get("role", "patient"),
    )

    db.session.add(user)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Registration successful",
        "user": user.to_dict(),
    }), 201


@auth_bp.post("/login")
def login():
    """Authenticate a user and create a server-side session."""
    data = _json_payload()
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))

    if not email or not password:
        return jsonify({
            "success": False,
            "message": "Email and password are required",
        }), 400

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({"success": False, "message": "Invalid email or password"}), 401

    if hasattr(user, "is_active") and not user.is_active:
        return jsonify({"success": False, "message": "Account is inactive"}), 403

    session.clear()
    session["user_id"] = user.id
    session.permanent = True

    return jsonify({
        "success": True,
        "message": "Login successful",
        "user": user.to_dict(),
    })


@auth_bp.post("/logout")
@login_required
def logout(_user):
    """End the current authenticated session."""
    session.clear()
    return jsonify({"success": True, "message": "Logout successful"})


@auth_bp.get("/me")
@login_required
def current_user(user):
    """Return the currently authenticated user."""
    return jsonify({"success": True, "user": user.to_dict()})


@auth_bp.post("/change-password")
@login_required
def change_password(user):
    """Change the password for the authenticated user."""
    data = _json_payload()
    current_password = str(data.get("current_password", ""))
    new_password = str(data.get("new_password", ""))

    if not current_password or not new_password:
        return jsonify({
            "success": False,
            "message": "Current and new passwords are required",
        }), 400

    if not user.check_password(current_password):
        return jsonify({"success": False, "message": "Current password is incorrect"}), 401

    if len(new_password) < 8:
        return jsonify({
            "success": False,
            "message": "New password must be at least 8 characters long",
        }), 400

    user.set_password(new_password)
    db.session.commit()

    return jsonify({"success": True, "message": "Password changed successfully"})
