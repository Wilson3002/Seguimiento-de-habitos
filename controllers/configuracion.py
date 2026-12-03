from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, session, url_for

from config import Config
from time_utils import local_now, real_local_now
from .web_auth import login_required


settings_bp = Blueprint("settings", __name__, url_prefix="/configuracion")


@settings_bp.get("")
@login_required
def index():
    theme = current_app.extensions["habittrack"]["users"].get_theme(session["user_id"])
    session["theme"] = theme
    return render_template("configuracion.html", theme=theme,
                           development_mode=Config.DEVELOPMENT_MODE,
                           simulation_enabled=Config.DEVELOPMENT_MODE and Config.DATE_SIMULATION_ENABLED,
                           simulation_days=Config.DATE_SIMULATION_DAYS,
                           real_now=real_local_now(), simulated_now=local_now())


@settings_bp.post("/apariencia")
@login_required
def appearance():
    theme = request.form.get("theme", "")
    try:
        current_app.extensions["habittrack"]["users"].set_theme(session["user_id"], theme)
        session["theme"] = theme
        flash("La apariencia se actualizó correctamente.", "success")
    except ValueError as exc:
        flash(str(exc), "danger")
    return redirect(url_for("settings.index"))


@settings_bp.post("/simulador")
@login_required
def simulate_date():
    if not Config.DEVELOPMENT_MODE:
        abort(404)

    action = request.form.get("action", "")
    if action == "real":
        Config.DATE_SIMULATION_ENABLED = False
        Config.DATE_SIMULATION_DAYS = 0
        flash("Se restauró la fecha y hora real.", "success")
        return redirect(url_for("settings.index"))

    if action == "set":
        try:
            days = int(request.form.get("days", ""))
        except (TypeError, ValueError):
            flash("Indica un número entero de días.", "danger")
            return redirect(url_for("settings.index"))
    elif action in {"yesterday", "tomorrow", "week"}:
        offset = {"yesterday": -1, "tomorrow": 1, "week": 7}[action]
        days = (Config.DATE_SIMULATION_DAYS if Config.DATE_SIMULATION_ENABLED else 0) + offset
    elif action == "enable":
        days = Config.DATE_SIMULATION_DAYS or 1
    else:
        abort(400)

    if not -36500 <= days <= 36500:
        flash("El desplazamiento debe estar entre -36500 y 36500 días.", "danger")
        return redirect(url_for("settings.index"))
    Config.DATE_SIMULATION_DAYS = days
    Config.DATE_SIMULATION_ENABLED = True
    flash("La fecha simulada se actualizó correctamente.", "success")
    return redirect(url_for("settings.index"))
