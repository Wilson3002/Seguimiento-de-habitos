from flask import Blueprint, current_app, render_template

from .web_auth import current_user_id, login_required
from .habitos import GOAL_TYPE_LABELS

history_bp = Blueprint("history", __name__, url_prefix="/historial")


@history_bp.get("")
@login_required
def index():
    rows = current_app.extensions["habittrack"]["tracking"].history(current_user_id())
    return render_template("historial.html", rows=rows, goal_labels=GOAL_TYPE_LABELS)
