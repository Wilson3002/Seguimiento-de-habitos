from flask import Blueprint, current_app, render_template

from .web_auth import current_user_id, login_required
from time_utils import local_today

web_bp = Blueprint("web", __name__)


def chart_series(days):
    return [{**day, "date": day["date"].isoformat()} for day in days]


def dashboard_data(user_id, today=None):
    services = current_app.extensions["habittrack"]
    today = today or local_today()
    habits = services["tracking"].list_today(user_id, today)
    habit_streaks = {}
    for habit in habits:
        current, best, completed_days = services["tracking"].streaks(habit["id"], habit["target"], today)
        habit_streaks[habit["id"]] = {"current": current, "best": best, "completed_days": completed_days}
    total = len(habits)
    completed = sum(habit["value"] is not None and habit["value"] >= habit["target"] for habit in habits)
    current_streak = max((streak["current"] for streak in habit_streaks.values()), default=0)
    return {
        "habits": habits,
        "habit_streaks": habit_streaks,
        "total": total,
        "completed": completed,
        "pending": total - completed,
        "percent": round(completed * 100 / total) if total else 0,
        "current_streak": current_streak,
        "today": today,
    }


@web_bp.get("/")
@login_required
def dashboard():
    today = local_today()
    data = dashboard_data(current_user_id(), today)
    data["weekly"] = current_app.extensions["habittrack"]["tracking"].weekly_stats(current_user_id(), today)
    data["weekly_chart"] = chart_series(data["weekly"])
    return render_template("dashboard.html", **data)


