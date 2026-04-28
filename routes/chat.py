from flask import Blueprint, request, jsonify, g
from middleware.auth import require_auth
from models.db import expenses_col, chat_col
from services.ai_service import get_chat_response
from datetime import datetime, timezone, timedelta
import pandas as pd

chat_bp = Blueprint("chat", __name__, url_prefix="/api/chat")


def _get_spending_context(user_id):
    """Build spending context for AI."""
    docs = list(expenses_col.find(
        {"user_id": user_id, "deleted": {"$ne": True}},
        {"_id": 0, "amount": 1, "category": 1, "date": 1}
    ))

    if not docs:
        return {}, None, None

    df = pd.DataFrame(docs)
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    df = df[df["amount"] > 0]

    if len(df) == 0:
        return {}, None, None

    df["date"] = pd.to_datetime(df["date"])
    cat = df.groupby("category")["amount"].sum().to_dict()
    cat = {k: round(v, 2) for k, v in cat.items()}

    now = datetime.now()
    monthly = df[
        (df["date"].dt.month == now.month) & (df["date"].dt.year == now.year)
    ]["amount"].sum()

    last_month = now.replace(day=1) - timedelta(days=1)
    last_monthly = df[
        (df["date"].dt.month == last_month.month) & (df["date"].dt.year == last_month.year)
    ]["amount"].sum()

    return cat, round(float(monthly), 2), round(float(last_monthly), 2)


def _get_chat_history(user_id, limit=5):
    """Get recent chat messages for context."""
    doc = chat_col.find_one(
        {"user_id": user_id},
        sort=[("created_at", -1)]
    )

    if not doc or "messages" not in doc:
        return []

    return doc["messages"][-limit:]


def _save_message(user_id, role, content):
    """Append message to conversation history."""
    msg = {
        "role": role,
        "content": content,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

    # Upsert: create or append
    result = chat_col.update_one(
        {"user_id": user_id, "active": True},
        {
            "$push": {"messages": msg},
            "$setOnInsert": {"created_at": datetime.now(timezone.utc).isoformat(), "active": True},
            "$set": {"updated_at": datetime.now(timezone.utc).isoformat()}
        },
        upsert=True
    )


# ---------- SEND MESSAGE ----------
@chat_bp.route("", methods=["POST"])
@require_auth
def send_message():
    data = request.get_json()
    message = data.get("message", "").strip()

    if not message:
        return jsonify({"error": "Message required"}), 400

    # Save user message
    _save_message(g.user_id, "user", message)

    # Build context
    spending_data, monthly, last_monthly = _get_spending_context(g.user_id)
    history = _get_chat_history(g.user_id, limit=5)

    # Format chat history for prompt
    history_text = "\n".join([
        f"{'User' if m['role'] == 'user' else 'Assistant'}: {m['content']}"
        for m in history[-4:]  # last 4 for prompt, current msg is already saved
    ])

    # Get AI response
    reply = get_chat_response(
        user_message=message,
        spending_data=spending_data,
        chat_history_text=history_text,
        monthly_data=monthly,
        last_month_data=last_monthly,
    )

    # Save AI response
    _save_message(g.user_id, "assistant", reply)

    return jsonify({"reply": reply})


# ---------- GET CHAT HISTORY ----------
@chat_bp.route("/history", methods=["GET"])
@require_auth
def get_history():
    doc = chat_col.find_one(
        {"user_id": g.user_id, "active": True},
        sort=[("created_at", -1)]
    )

    if not doc:
        return jsonify({"messages": []})

    messages = []
    for m in doc.get("messages", []):
        messages.append({
            "role": m["role"],
            "content": m["content"],
            "timestamp": m.get("timestamp", ""),
        })

    return jsonify({"messages": messages})


# ---------- CLEAR CHAT ----------
@chat_bp.route("/history", methods=["DELETE"])
@require_auth
def clear_history():
    chat_col.update_many(
        {"user_id": g.user_id},
        {"$set": {"active": False}}
    )
    return jsonify({"success": True})
