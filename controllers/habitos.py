from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for
from urllib.parse import urlsplit

from .web_auth import current_user_id, login_required
from .web import dashboard_data

habits_bp = Blueprint("habits", __name__, url_prefix="/habitos")

SUGGESTED = [
    ("exercise", "Hacer ejercicio", "MINUTES", 30, ""),
    ("teeth", "Cepillarse los dientes", "TIMES", 2, ""),
    ("study", "Estudiar", "MINUTES", 60, ""),
    ("water", "Beber suficiente agua", "GLASSES", 8, ""),
    ("reading", "Leer un libro", "PAGES", 10, ""),
    ("sleep", "Dormir temprano", "HOURS", 8, ""),
    ("healthy_food", "Comer saludable", "TIMES", 3, ""),
    ("meditate", "Meditar", "MINUTES", 15, ""),
]
GOAL_TYPES = ("MINUTES", "HOURS", "GLASSES", "PAGES", "TIMES", "CUSTOM")
GOAL_TYPE_LABELS = {
    "MINUTES": "MINUTOS",
    "HOURS": "HORAS",
    "GLASSES": "VASOS",
    "PAGES": "PÁGINAS",
    "TIMES": "VECES",
    "CUSTOM": "PERSONALIZADO",
}


def habit_services():
    services = current_app.extensions["habittrack"]
    return services["habits"], services["tracking"]


def find_owned(habits, user_id, habit_id):
    return next((habit for habit in habits.list_for_user(user_id) if habit["id"] == habit_id), None)


def redirect_to_local_referrer(fallback):
    referrer = request.referrer
    if referrer:
        parsed = urlsplit(referrer)
        if parsed.netloc == request.host and parsed.scheme in {"http", "https"}:
            return redirect(referrer)
    return redirect(url_for(fallback))


@habits_bp.get("")
@login_required
def index():
    data = dashboard_data(current_user_id())
    return render_template("habitos.html", **data, suggested=SUGGESTED, goal_labels=GOAL_TYPE_LABELS)


@habits_bp.route("/nuevo", methods=["GET", "POST"])
@login_required
def create():
    return save_habit(None)


@habits_bp.route("/<int:habit_id>/editar", methods=["GET", "POST"])
@login_required
def edit(habit_id):
    habits, _ = habit_services()
    habit = find_owned(habits, current_user_id(), habit_id)
    if not habit:
        flash("No se encontró ese hábito.", "danger")
        return redirect(url_for("habits.index"))
    return save_habit(habit)


def save_habit(existing):
    habits, _ = habit_services()
    user_id = current_user_id()
    if request.method == "POST":
        try:
            try:
                target = float(request.form.get("target", ""))
            except (ValueError, TypeError):
                raise ValueError("La cantidad objetivo debe ser numérica.")
            habits.save(user_id,
                        request.form.get("name", ""),
                        request.form.get("goal_type", ""),
                        target,
                        request.form.get("custom_unit", ""),
                        existing["id"] if existing else None)
            flash("El hábito se actualizó correctamente." if existing else "El hábito se guardó correctamente.", "success")
            return redirect(url_for("habits.index"))
        except (ValueError, TypeError) as exc:
            flash(str(exc) or "Revisa los datos del hábito.", "danger")
    return render_template("habit_form.html", habit=existing, goal_types=GOAL_TYPES, goal_labels=GOAL_TYPE_LABELS)


@habits_bp.post("/<int:habit_id>/eliminar")
@login_required
def delete(habit_id):
    habits, _ = habit_services()
    if not find_owned(habits, current_user_id(), habit_id):
        flash("No se encontró ese hábito.", "danger")
    else:
        habits.delete(current_user_id(), habit_id)
        flash("El hábito se eliminó correctamente.", "success")
    return redirect(url_for("habits.index"))


@habits_bp.post("/sugeridos")
@login_required
def suggested():
    keys = set(request.form.getlist("habit_key"))
    choices = [(name, goal_type, target, unit) for key, name, goal_type, target, unit in SUGGESTED if key in keys]
    if not choices:
        flash("Selecciona al menos un hábito.", "warning")
        return redirect(url_for("habits.index"))
    added, skipped = current_app.extensions["habittrack"]["habits"].add_defaults(current_user_id(), choices)
    if added:
        flash(f"Se agregó {added} hábito." if added == 1 else f"Se agregaron {added} hábitos.", "success")
    if skipped:
        flash(f"Se omitió {skipped} hábito que ya existía." if skipped == 1 else f"Se omitieron {skipped} hábitos que ya existían.", "info")
    return redirect(url_for("habits.index"))


@habits_bp.post("/<int:habit_id>/progreso")
@login_required
def add_progress(habit_id):
    habits, tracking = habit_services()
    habit = find_owned(habits, current_user_id(), habit_id)
    try:
        if not habit:
            raise ValueError("No se encontró ese hábito.")
        try:
            value = float(request.form.get("value", ""))
        except (ValueError, TypeError):
            raise ValueError("El valor registrado debe ser numérico.")
        tracking.record(current_user_id(), habit, value, request.form.get("date"))
        flash("El progreso se actualizó correctamente.", "success")
    except (ValueError, TypeError) as exc:
        flash(str(exc) or "Ingresa un valor válido.", "danger")
    return redirect_to_local_referrer("habits.index")


@habits_bp.post("/<int:habit_id>/corregir")
@login_required
def correct_progress(habit_id):
    habits, tracking = habit_services()
    habit = find_owned(habits, current_user_id(), habit_id)
    try:
        if not habit:
            raise ValueError("No se encontró ese hábito.")
        try:
            value = float(request.form.get("value", ""))
        except (ValueError, TypeError):
            raise ValueError("El valor registrado debe ser numérico.")
        tracking.correct(current_user_id(), habit, value, request.form.get("date"))
        flash("El progreso se actualizó correctamente.", "success")
    except (ValueError, TypeError) as exc:
        flash(str(exc) or "Ingresa un valor válido.", "danger")
    return redirect_to_local_referrer("habits.index")
