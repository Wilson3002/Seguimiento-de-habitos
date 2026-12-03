from flask import Blueprint, current_app, render_template

from .web import chart_series, dashboard_data
from .web_auth import current_user_id, login_required
from time_utils import local_today

stats_bp = Blueprint("stats", __name__, url_prefix="/estadisticas")


@stats_bp.get("")
@login_required
def index():
    services = current_app.extensions["habittrack"]
    today = local_today()
    data = dashboard_data(current_user_id(), today)
    data["weekly"] = services["tracking"].weekly_stats(current_user_id(), today)
    data["weekly_chart"] = chart_series(data["weekly"])
    historical_habits = services["habits"].list_for_user(current_user_id(), include_archived=True)
    data["best_streak"] = max((services["tracking"].streaks(h["id"], h["target"], today)[1] for h in historical_habits), default=0)
    recorded = [day for day in data["weekly"] if day["has_logs"]]
    data["weekly_average"] = sum(day["percent"] for day in recorded) / len(recorded) if recorded else 0
    data["best_day"] = max(recorded, key=lambda day: (day["percent"], day["completed"])) if recorded else None
    return render_template("estadisticas.html", **data)
