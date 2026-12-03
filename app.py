import hmac
import secrets
from datetime import date

from flask import Flask, abort, render_template, request, session

from config import Config
from controllers.estadisticas import stats_bp
from controllers.configuracion import settings_bp
from controllers.calendario import calendar_bp
from controllers.habitos import habits_bp
from controllers.historial import history_bp
from controllers.login import auth_bp
from controllers.web import web_bp
from controllers.login_controller import LoginController
from database.conexion import Database
from models.habito import Habito
from models.seguimiento import Seguimiento
from models.usuario import Usuario
from time_utils import local_today


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    database = Database(app.config["DATABASE_PATH"])
    users = Usuario(database)
    habits = Habito(database)
    tracking = Seguimiento(database)
    app.extensions["habittrack"] = {
        "database": database,
        "users": users,
        "habits": habits,
        "tracking": tracking,
        "login_controller": LoginController(users),
    }

    app.register_blueprint(auth_bp)
    app.register_blueprint(web_bp)
    app.register_blueprint(habits_bp)
    app.register_blueprint(stats_bp)
    app.register_blueprint(history_bp)
    app.register_blueprint(settings_bp)
    app.register_blueprint(calendar_bp)

    @app.before_request
    def protect_post_requests():
        if "_csrf_token" not in session:
            session["_csrf_token"] = secrets.token_urlsafe(32)
        if request.method == "POST":
            expected = session.get("_csrf_token", "")
            supplied = request.form.get("_csrf_token", "")
            if not expected or not supplied or not hmac.compare_digest(expected, supplied):
                abort(400, description="El formulario expiró. Actualiza la página e inténtalo de nuevo.")

    @app.context_processor
    def template_context():
        return {"csrf_token": session.get("_csrf_token", ""),
                "current_username": session.get("username"),
                "current_theme": session.get("theme", "light"),
                "application_date": local_today().isoformat()}

    @app.template_filter("fecha_es")
    def fecha_es(value):
        if isinstance(value, str):
            value = date.fromisoformat(value[:10])
        return value.strftime("%d/%m/%Y")

    @app.template_filter("dia_es")
    def dia_es(value):
        dias = ("lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo")
        return dias[value.weekday()]

    @app.template_filter("numero_es")
    def numero_es(value):
        return format(float(value), "g").replace(".", ",")

    @app.errorhandler(400)
    def bad_request(error):
        return render_template("error.html", code=400, message=getattr(error, "description", "Solicitud no válida.")), 400

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("error.html", code=404, message="No encontramos esa página."), 404

    @app.errorhandler(405)
    def method_not_allowed(_error):
        return render_template("error.html", code=405, message="Esta acción no está disponible en esta página."), 405

    @app.errorhandler(500)
    def internal_error(_error):
        return render_template("error.html", code=500, message="Ocurrió un error inesperado. Inténtalo de nuevo."), 500

    @app.get("/healthz")
    def healthz():
        return {"service": "HabitTrack", "status": "ok", "date": local_today().isoformat()}

    @app.get("/favicon.ico")
    def favicon():
        return "", 204

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False, threaded=True, use_reloader=False)
