from flask import Blueprint, request, jsonify
import bcrypt
import jwt
import re
from datetime import datetime, timezone, timedelta
from models.db import users_col, expenses_col
from config import JWT_SECRET, JWT_EXPIRY

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def _generate_token(user):
    """Generate a JWT token for the user."""
    payload = {
        "user_id": str(user["_id"]),
        "email": user["email"],
        "name": user["name"],
        "exp": datetime.now(timezone.utc) + timedelta(seconds=JWT_EXPIRY),
        "iat": datetime.now(timezone.utc),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")


def _user_response(user, token):
    """Format user data for API response."""
    return {
        "token": token,
        "user": {
            "id": str(user["_id"]),
            "name": user["name"],
            "email": user["email"],
            "created_at": user.get("created_at", ""),
        },
    }


# ---------- SIGNUP ----------
@auth_bp.route("/signup", methods=["POST"])
def signup():
    data = request.get_json()
    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    # Validation
    if not name or len(name) < 2:
        return jsonify({"error": "Name must be at least 2 characters"}), 400
    if not email or not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        return jsonify({"error": "Valid email is required"}), 400
    if not password or len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400

    # Check existing
    if users_col.find_one({"email": email}):
        return jsonify({"error": "Email already registered"}), 409

    # Hash password
    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())

    user_doc = {
        "name": name,
        "email": email,
        "password": hashed,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "monthly_budget": 0,
    }

    result = users_col.insert_one(user_doc)
    user_doc["_id"] = result.inserted_id

    # Assign any existing unowned expenses to this user
    expenses_col.update_many(
        {"user_id": {"$exists": False}},
        {"$set": {"user_id": str(result.inserted_id)}}
    )

    token = _generate_token(user_doc)
    return jsonify(_user_response(user_doc, token)), 201


# ---------- LOGIN ----------
@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({"error": "Email and password required"}), 400

    user = users_col.find_one({"email": email})
    if not user:
        return jsonify({"error": "Invalid email or password"}), 401

    if not bcrypt.checkpw(password.encode("utf-8"), user["password"]):
        return jsonify({"error": "Invalid email or password"}), 401

    token = _generate_token(user)
    return jsonify(_user_response(user, token))


# ---------- GET CURRENT USER ----------
@auth_bp.route("/me", methods=["GET"])
def get_me():
    from middleware.auth import require_auth

    @require_auth
    def _inner():
        from flask import g
        user = users_col.find_one({"_id": __import__("bson").ObjectId(g.user_id)})
        if not user:
            return jsonify({"error": "User not found"}), 404

        return jsonify({
            "user": {
                "id": str(user["_id"]),
                "name": user["name"],
                "email": user["email"],
                "created_at": user.get("created_at", ""),
                "monthly_budget": user.get("monthly_budget", 0),
            }
        })

    return _inner()


# ---------- UPDATE PROFILE ----------
@auth_bp.route("/profile", methods=["PUT"])
def update_profile():
    from middleware.auth import require_auth

    @require_auth
    def _inner():
        from flask import g
        import bson

        data = request.get_json()
        updates = {}

        if "name" in data and data["name"].strip():
            updates["name"] = data["name"].strip()
        if "monthly_budget" in data:
            updates["monthly_budget"] = float(data["monthly_budget"])

        if not updates:
            return jsonify({"error": "No valid fields to update"}), 400

        users_col.update_one(
            {"_id": bson.ObjectId(g.user_id)},
            {"$set": updates}
        )

        return jsonify({"success": True, "updated": updates})

    return _inner()
