from flask import Blueprint, request, jsonify, g
from middleware.auth import require_auth
from models.db import expenses_col
from services.ai_service import classify_expense
from datetime import datetime, timezone
from bson import ObjectId
import re

expenses_bp = Blueprint("expenses", __name__, url_prefix="/api/expenses")


# ---------- ADD EXPENSE ----------
@expenses_bp.route("", methods=["POST"])
@require_auth
def add_expense():
    data = request.get_json()
    description = data.get("description", "").strip()

    if not description:
        return jsonify({"error": "Description required"}), 400

    # Extract amount
    match = re.search(r'\d+\.?\d*', description.lower())
    if not match:
        return jsonify({"error": "Could not find amount in description"}), 400

    amount = float(match.group())
    if amount <= 0:
        return jsonify({"error": "Amount must be positive"}), 400

    # AI categorization with fallback
    category = classify_expense(description)

    doc = {
        "user_id": g.user_id,
        "description": description,
        "amount": amount,
        "category": category,
        "date": data.get("date", datetime.now(timezone.utc).strftime("%Y-%m-%d")),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "deleted": False,
    }

    result = expenses_col.insert_one(doc)

    return jsonify({
        "id": str(result.inserted_id),
        "amount": amount,
        "category": category,
        "date": doc["date"],
        "description": description,
    }), 201


# ---------- LIST EXPENSES (with pagination, filters, search) ----------
@expenses_bp.route("", methods=["GET"])
@require_auth
def list_expenses():
    page = int(request.args.get("page", 1))
    limit = int(request.args.get("limit", 20))
    category = request.args.get("category")
    date_from = request.args.get("date_from")
    date_to = request.args.get("date_to")
    search = request.args.get("search")
    sort_by = request.args.get("sort", "date")
    sort_order = -1 if request.args.get("order", "desc") == "desc" else 1

    # Build query
    query = {"user_id": g.user_id, "deleted": {"$ne": True}}

    if category and category != "All":
        query["category"] = category
    if date_from:
        query.setdefault("date", {})["$gte"] = date_from
    if date_to:
        query.setdefault("date", {})["$lte"] = date_to
    if search:
        query["$or"] = [
            {"description": {"$regex": search, "$options": "i"}},
            {"category": {"$regex": search, "$options": "i"}},
        ]

    # Count total
    total = expenses_col.count_documents(query)

    # Fetch page
    skip = (page - 1) * limit
    sort_field = sort_by if sort_by in ["date", "amount", "category"] else "date"

    docs = list(
        expenses_col.find(query)
        .sort(sort_field, sort_order)
        .skip(skip)
        .limit(limit)
    )

    expenses = []
    for d in docs:
        expenses.append({
            "id": str(d["_id"]),
            "amount": d.get("amount", 0),
            "category": d.get("category", "Other"),
            "date": d.get("date", ""),
            "description": d.get("description", ""),
        })

    return jsonify({
        "expenses": expenses,
        "total": total,
        "page": page,
        "limit": limit,
        "pages": (total + limit - 1) // limit,
    })


# ---------- UPDATE EXPENSE ----------
@expenses_bp.route("/<expense_id>", methods=["PUT"])
@require_auth
def update_expense(expense_id):
    try:
        oid = ObjectId(expense_id)
    except Exception:
        return jsonify({"error": "Invalid expense ID"}), 400

    existing = expenses_col.find_one({"_id": oid, "user_id": g.user_id, "deleted": {"$ne": True}})
    if not existing:
        return jsonify({"error": "Expense not found"}), 404

    data = request.get_json()
    updates = {}

    if "amount" in data:
        updates["amount"] = float(data["amount"])
    if "category" in data:
        updates["category"] = data["category"]
    if "date" in data:
        updates["date"] = data["date"]
    if "description" in data:
        updates["description"] = data["description"]

    if not updates:
        return jsonify({"error": "No fields to update"}), 400

    updates["updated_at"] = datetime.now(timezone.utc).isoformat()

    expenses_col.update_one({"_id": oid}, {"$set": updates})

    return jsonify({"success": True, "updated": updates})


# ---------- SOFT DELETE ----------
@expenses_bp.route("/<expense_id>", methods=["DELETE"])
@require_auth
def delete_expense(expense_id):
    try:
        oid = ObjectId(expense_id)
    except Exception:
        return jsonify({"error": "Invalid expense ID"}), 400

    result = expenses_col.update_one(
        {"_id": oid, "user_id": g.user_id, "deleted": {"$ne": True}},
        {"$set": {"deleted": True, "deleted_at": datetime.now(timezone.utc).isoformat()}}
    )

    if result.modified_count == 0:
        return jsonify({"error": "Expense not found"}), 404

    return jsonify({"success": True})
