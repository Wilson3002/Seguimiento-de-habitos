from datetime import date

from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for

from time_utils import local_today
from .web_auth import login_required


calendar_bp = Blueprint("calendar", __name__, url_prefix="/calendario")
MONTHS = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
          "septiembre", "octubre", "noviembre", "diciembre")
WEEKDAYS = ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo")


def month_start(value):
    try:
        year, month = value.split("-", 1)
        return date(int(year), int(month), 1)
    except (AttributeError, TypeError, ValueError):
        raise ValueError("El mes seleccionado no es válido.")


def month_shift(value, amount):
    index = value.year * 12 + value.month - 1 + amount
    return date(index // 12, index % 12 + 1, 1)


@calendar_bp.get("")
@login_required
def index():
    today = local_today()
    try:
        selected_month = month_start(request.args.get("month") or today.strftime("%Y-%m"))
    except ValueError as exc:
        flash(str(exc), "warning")
        return redirect(url_for("calendar.index"))

    calendar = current_app.extensions["habittrack"]["tracking"].month_calendar(
        session["user_id"], selected_month.year, selected_month.month, today)
    by_date = {item["date"]: item for item in calendar["days"]}
    grid_weeks = []
    for week in calendar["weeks"]:
        cells = []
        for day in week:
            if day.month != selected_month.month:
                cells.append({"date": day, "in_month": False})
            else:
                cells.append({**by_date[day], "in_month": True,
                              "selected": request.args.get("date") == day.isoformat()})
        grid_weeks.append(cells)

    selected = None
    date_arg = request.args.get("date")
    if date_arg:
        try:
            selected = date.fromisoformat(date_arg)
        except ValueError:
            flash("La fecha seleccionada no es válida.", "warning")
    elif selected_month.year == today.year and selected_month.month == today.month:
        selected = today
    elif calendar["last"] < today:
        selected = calendar["last"]

    if selected and (selected.month != selected_month.month or selected.year != selected_month.year or selected > today):
        if selected > today:
            flash("No es posible consultar fechas futuras.", "warning")
        selected = None
    if selected:
        for week in grid_weeks:
            for cell in week:
                cell["selected"] = cell.get("date") == selected
    detail = current_app.extensions["habittrack"]["tracking"].daily_summary(session["user_id"], selected) if selected else None
    previous_month = month_shift(selected_month, -1)
    next_month = month_shift(selected_month, 1)
    return render_template("calendario.html", today=today, selected=selected, detail=detail,
                           month=selected_month, month_name=MONTHS[selected_month.month - 1].capitalize(),
                           previous_month=previous_month.strftime("%Y-%m"), next_month=next_month.strftime("%Y-%m"),
                           weeks=grid_weeks, weekdays=WEEKDAYS, month_stats=calendar["stats"])


@calendar_bp.post("/<int:habit_id>/progreso")
@login_required
def progress(habit_id):
    tracking = current_app.extensions["habittrack"]["tracking"]
    try:
        selected = tracking.normalize_day(request.form.get("date"))
        if selected > local_today():
            raise ValueError("No se puede registrar progreso en una fecha futura.")
        action = request.form.get("action")
        if action not in {"agregar", "corregir"}:
            raise ValueError("La acción de progreso no es válida.")
        habit = {"id": habit_id}
        method = tracking.record if action == "agregar" else tracking.correct
        method(session["user_id"], habit, request.form.get("value", ""), selected)
        flash("El progreso se actualizó correctamente.", "success")
    except ValueError as exc:
        flash(str(exc), "danger")
        try:
            selected = tracking.normalize_day(request.form.get("date"))
        except ValueError:
            selected = local_today()
    return redirect(url_for("calendar.index", month=selected.strftime("%Y-%m"), date=selected.isoformat()))
