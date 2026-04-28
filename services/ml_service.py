import numpy as np
import pandas as pd
from datetime import datetime
from models.db import expenses_col


def get_user_expenses_df(user_id):
    """Get user's active expenses as DataFrame."""
    docs = list(expenses_col.find(
        {"user_id": user_id, "deleted": {"$ne": True}},
        {"_id": 0, "amount": 1, "category": 1, "date": 1}
    ))
    if not docs:
        return pd.DataFrame(columns=["amount", "category", "date"])
    df = pd.DataFrame(docs)
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    df = df.dropna(subset=["amount"])
    df = df[df["amount"] > 0]
    df["date"] = pd.to_datetime(df["date"])
    return df.sort_values("date")


def predict_spending(user_id, months=1):
    """Predict future spending using EMA + weighted linear regression."""
    df = get_user_expenses_df(user_id)

    if len(df) < 3:
        avg = float(df["amount"].mean()) if len(df) > 0 else 0
        return {
            "total": round(avg * 30 * months, 2),
            "confidence": "low",
            "method": "average",
            "by_category": {},
        }

    # Aggregate by month
    df["month"] = df["date"].dt.to_period("M")
    monthly = df.groupby("month")["amount"].sum()

    if len(monthly) < 2:
        avg = float(monthly.mean())
        return {
            "total": round(avg * months, 2),
            "confidence": "low",
            "method": "average",
            "by_category": {},
        }

    values = monthly.values.astype(float)

    # EMA (Exponential Moving Average) — gives more weight to recent data
    alpha = 0.3
    ema = values[0]
    for v in values[1:]:
        ema = alpha * v + (1 - alpha) * ema

    # Weighted Linear Regression — recent data points have higher weight
    n = len(values)
    x = np.arange(n).reshape(-1, 1)
    y = values
    weights = np.array([1 + i * 0.5 for i in range(n)])  # linear increasing weights

    # Weighted least squares
    W = np.diag(weights)
    X = np.hstack([x, np.ones((n, 1))])
    try:
        beta = np.linalg.inv(X.T @ W @ X) @ X.T @ W @ y
        trend_pred = float(beta[0] * (n + months - 1) + beta[1])
    except np.linalg.LinAlgError:
        trend_pred = float(values[-1])

    # Blend EMA and trend
    prediction = 0.6 * ema + 0.4 * max(trend_pred, 0)
    total_prediction = max(round(prediction * months, 2), 0)

    # Per-category prediction
    cat_monthly = df.groupby(["month", "category"])["amount"].sum().reset_index()
    by_category = {}
    for cat in df["category"].unique():
        cat_data = cat_monthly[cat_monthly["category"] == cat]["amount"].values
        if len(cat_data) > 0:
            cat_ema = cat_data[0]
            for v in cat_data[1:]:
                cat_ema = alpha * v + (1 - alpha) * cat_ema
            by_category[cat] = round(float(cat_ema) * months, 2)

    # Confidence
    if n >= 6:
        confidence = "high"
    elif n >= 3:
        confidence = "medium"
    else:
        confidence = "low"

    return {
        "total": total_prediction,
        "confidence": confidence,
        "method": "ema_weighted_regression",
        "months": months,
        "by_category": by_category,
    }


def detect_habits(user_id):
    """Detect spending habits and patterns."""
    df = get_user_expenses_df(user_id)
    habits = []

    if len(df) < 5:
        return {"habits": [{"type": "info", "message": "Add more expenses to see spending pattern insights."}]}

    # Weekend vs Weekday
    df["is_weekend"] = df["date"].dt.dayofweek >= 5
    weekend_total = df[df["is_weekend"]]["amount"].sum()
    weekday_total = df[~df["is_weekend"]]["amount"].sum()
    weekend_days = max(df[df["is_weekend"]]["date"].dt.date.nunique(), 1)
    weekday_days = max(df[~df["is_weekend"]]["date"].dt.date.nunique(), 1)
    weekend_avg = weekend_total / weekend_days
    weekday_avg = weekday_total / weekday_days

    if weekend_avg > weekday_avg * 1.3:
        habits.append({
            "type": "weekend_spender",
            "message": f"You spend {int((weekend_avg/weekday_avg - 1) * 100)}% more on weekends (₹{int(weekend_avg)}/day vs ₹{int(weekday_avg)}/day).",
            "icon": "📅",
        })

    # Time of month
    df["day_of_month"] = df["date"].dt.day
    first_half = df[df["day_of_month"] <= 15]["amount"].sum()
    second_half = df[df["day_of_month"] > 15]["amount"].sum()
    if first_half > second_half * 1.5:
        habits.append({
            "type": "early_spender",
            "message": "You tend to spend more in the first half of the month.",
            "icon": "📆",
        })
    elif second_half > first_half * 1.5:
        habits.append({
            "type": "late_spender",
            "message": "You tend to spend more in the second half of the month.",
            "icon": "📆",
        })

    # Top category dominance
    cat_totals = df.groupby("category")["amount"].sum()
    total = cat_totals.sum()
    if total > 0:
        top_cat = cat_totals.idxmax()
        top_pct = (cat_totals.max() / total) * 100
        if top_pct > 40:
            habits.append({
                "type": "category_dominant",
                "message": f"{top_cat} dominates your spending at {int(top_pct)}% of total.",
                "icon": "🎯",
            })

    # Frequency
    avg_per_day = len(df) / max(df["date"].dt.date.nunique(), 1)
    if avg_per_day > 3:
        habits.append({
            "type": "frequent_spender",
            "message": f"You average {avg_per_day:.1f} transactions per day — consider consolidating purchases.",
            "icon": "🔄",
        })

    if not habits:
        habits.append({
            "type": "balanced",
            "message": "Your spending patterns look fairly balanced. Keep it up! 👍",
            "icon": "✅",
        })

    return {"habits": habits}
