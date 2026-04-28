import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from models.db import expenses_col
from services.ai_service import get_financial_insight


def get_user_expenses_df(user_id):
    """Get user's active expenses as a DataFrame."""
    docs = list(expenses_col.find(
        {"user_id": user_id, "deleted": {"$ne": True}},
        {"_id": 0, "amount": 1, "category": 1, "date": 1, "description": 1}
    ))

    if not docs:
        return pd.DataFrame(columns=["amount", "category", "date", "description"])

    df = pd.DataFrame(docs)
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    df = df.dropna(subset=["date", "amount"])
    df = df[df["amount"] > 0]
    df["date"] = pd.to_datetime(df["date"])
    return df


def compute_summary(user_id):
    """Full analytics summary."""
    df = get_user_expenses_df(user_id)
    now = datetime.now()

    if len(df) == 0:
        return {
            "monthly": 0, "yearly": 0, "categories": {},
            "trend": [], "anomaly": "", "budget": 0,
            "savings": 0, "pattern": "",
            "insight": "No data available. Add some expenses first!",
            "total_transactions": 0, "daily_average": 0,
        }

    # Monthly / yearly
    monthly = df[
        (df["date"].dt.month == now.month) & (df["date"].dt.year == now.year)
    ]["amount"].sum()

    yearly = df[df["date"].dt.year == now.year]["amount"].sum()

    # Categories
    categories = df.groupby("category")["amount"].sum().to_dict()
    categories = {k: round(float(v), 2) for k, v in categories.items()}

    # Trend (daily)
    trend_df = df.groupby(df["date"].dt.date)["amount"].sum()
    trend = [{"date": str(k), "amount": round(float(v), 2)} for k, v in trend_df.items()]

    # Anomaly detection
    anomalies = []
    for cat in df["category"].unique():
        cdf = df[df["category"] == cat]
        if len(cdf) >= 3:
            mean = cdf["amount"].mean()
            latest = cdf.iloc[-1]["amount"]
            if latest > mean * 1.5:
                anomalies.append(f"⚠️ High spending in {cat} (₹{int(latest)} vs avg ₹{int(mean)})")
    anomaly = "\n".join(anomalies)

    # Budget + Savings
    total = sum(categories.values())
    top = max(categories, key=categories.get) if categories else "None"
    percent = round((categories.get(top, 0) / total) * 100, 2) if total > 0 else 0

    savings = round(categories.get(top, 0) * 0.2 * 12, 2)
    budget = round((yearly / max(now.month, 1)) * 0.8, 2) if yearly > 0 else 0

    # Daily average
    days_in_month = now.day
    daily_avg = round(float(monthly) / max(days_in_month, 1), 2)

    # Pattern
    pattern = ""
    if percent > 50:
        pattern = f"You are heavily spending on {top} ({percent}% of total)."

    # AI insight
    insight = get_financial_insight(categories, total, top, percent)

    return {
        "monthly": round(float(monthly), 2),
        "yearly": round(float(yearly), 2),
        "categories": categories,
        "trend": trend,
        "anomaly": anomaly,
        "budget": float(budget),
        "savings": float(savings),
        "pattern": pattern,
        "insight": insight,
        "total_transactions": len(df),
        "daily_average": daily_avg,
        "top_category": top,
        "top_percent": percent,
    }


def compute_comparison(user_id):
    """Compare this month vs last month."""
    df = get_user_expenses_df(user_id)
    now = datetime.now()

    this_month = df[
        (df["date"].dt.month == now.month) & (df["date"].dt.year == now.year)
    ]
    last = now.replace(day=1) - timedelta(days=1)
    last_month = df[
        (df["date"].dt.month == last.month) & (df["date"].dt.year == last.year)
    ]

    this_total = round(float(this_month["amount"].sum()), 2)
    last_total = round(float(last_month["amount"].sum()), 2)

    change = round(this_total - last_total, 2)
    change_pct = round((change / last_total) * 100, 2) if last_total > 0 else 0

    # Category comparison
    this_cat = this_month.groupby("category")["amount"].sum().to_dict()
    last_cat = last_month.groupby("category")["amount"].sum().to_dict()

    all_cats = set(list(this_cat.keys()) + list(last_cat.keys()))
    cat_comparison = {}
    for cat in all_cats:
        t = round(float(this_cat.get(cat, 0)), 2)
        l = round(float(last_cat.get(cat, 0)), 2)
        cat_comparison[cat] = {
            "this_month": t,
            "last_month": l,
            "change": round(t - l, 2),
        }

    return {
        "this_month": this_total,
        "last_month": last_total,
        "change": change,
        "change_percent": change_pct,
        "categories": cat_comparison,
    }


def compute_heatmap(user_id):
    """Day-of-week spending heatmap data."""
    df = get_user_expenses_df(user_id)

    if len(df) == 0:
        return {"data": []}

    df["day_of_week"] = df["date"].dt.day_name()
    days_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

    pivot = df.groupby(["day_of_week", "category"])["amount"].sum().reset_index()

    heatmap = []
    for _, row in pivot.iterrows():
        heatmap.append({
            "day": row["day_of_week"],
            "category": row["category"],
            "amount": round(float(row["amount"]), 2),
        })

    return {"data": heatmap, "days": days_order}


def compute_alerts(user_id):
    """Smart overspending alerts."""
    df = get_user_expenses_df(user_id)
    now = datetime.now()
    alerts = []

    if len(df) < 3:
        return {"alerts": []}

    # Category-level alerts
    this_month = df[
        (df["date"].dt.month == now.month) & (df["date"].dt.year == now.year)
    ]
    all_monthly = df.groupby([df["date"].dt.to_period("M"), "category"])["amount"].sum()

    for cat in this_month["category"].unique():
        cat_history = []
        for period in all_monthly.index.get_level_values(0).unique():
            if (period, cat) in all_monthly.index:
                cat_history.append(float(all_monthly[period, cat]))

        if len(cat_history) >= 2:
            avg = np.mean(cat_history[:-1]) if len(cat_history) > 1 else cat_history[0]
            current = cat_history[-1] if cat_history else 0
            if current > avg * 1.5 and avg > 0:
                alerts.append({
                    "type": "overspending",
                    "category": cat,
                    "current": round(current, 2),
                    "average": round(avg, 2),
                    "message": f"You're spending {round((current/avg - 1) * 100)}% more on {cat} than usual!",
                })

    # Weekend vs weekday
    if len(df) >= 5:
        df["is_weekend"] = df["date"].dt.dayofweek >= 5
        weekend_avg = df[df["is_weekend"]]["amount"].mean()
        weekday_avg = df[~df["is_weekend"]]["amount"].mean()
        if weekend_avg > weekday_avg * 1.5:
            alerts.append({
                "type": "pattern",
                "message": f"Weekend spending (₹{int(weekend_avg)} avg) is significantly higher than weekdays (₹{int(weekday_avg)} avg).",
            })

    return {"alerts": alerts}
