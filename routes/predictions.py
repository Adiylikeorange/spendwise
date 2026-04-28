from flask import Blueprint, request, jsonify, g
from middleware.auth import require_auth
from services.ml_service import predict_spending, detect_habits

predictions_bp = Blueprint("predictions", __name__, url_prefix="/api/predict")


@predictions_bp.route("", methods=["POST"])
@require_auth
def predict():
    data = request.get_json()
    months = int(data.get("months", 1))

    if months < 1 or months > 24:
        return jsonify({"error": "Months must be between 1 and 24"}), 400

    result = predict_spending(g.user_id, months)
    return jsonify(result)


@predictions_bp.route("/habits", methods=["GET"])
@require_auth
def habits():
    return jsonify(detect_habits(g.user_id))
