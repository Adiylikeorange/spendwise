from flask import Blueprint, request, jsonify, g
from middleware.auth import require_auth
from services.analytics_service import (
    compute_summary, compute_comparison, compute_heatmap, compute_alerts
)

analytics_bp = Blueprint("analytics", __name__, url_prefix="/api/analytics")


@analytics_bp.route("/summary", methods=["GET"])
@require_auth
def summary():
    return jsonify(compute_summary(g.user_id))


@analytics_bp.route("/comparison", methods=["GET"])
@require_auth
def comparison():
    return jsonify(compute_comparison(g.user_id))


@analytics_bp.route("/heatmap", methods=["GET"])
@require_auth
def heatmap():
    return jsonify(compute_heatmap(g.user_id))


@analytics_bp.route("/alerts", methods=["GET"])
@require_auth
def alerts():
    return jsonify(compute_alerts(g.user_id))
