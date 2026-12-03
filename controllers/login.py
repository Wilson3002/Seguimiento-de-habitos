from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for
from urllib.parse import urlsplit

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("web.dashboard"))
    if request.method == "POST":
        try:
            user = current_app.extensions["habittrack"]["users"].authenticate(
                request.form.get("username", ""), request.form.get("password", ""))
            if not user:
                raise ValueError("Usuario o contraseña incorrectos.")
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["theme"] = user.get("theme", "light")
            session.permanent = True
            flash("Sesión iniciada correctamente.", "success")
            destination = request.args.get("next", "")
            parsed = urlsplit(destination)
            if not parsed.path.startswith("/") or parsed.netloc or "\\" in parsed.path:
                destination = url_for("web.dashboard")
            return redirect(destination)
        except ValueError as exc:
            flash(str(exc), "danger")
    return render_template("login.html")


@auth_bp.route("/registro", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("web.dashboard"))
    if request.method == "POST":
        try:
            current_app.extensions["habittrack"]["login_controller"].register(
                request.form.get("username", ""),
                request.form.get("password", ""),
                request.form.get("confirmation", ""),
            )
            flash("Cuenta creada correctamente. Ya puedes iniciar sesión.", "success")
            return redirect(url_for("auth.login"))
        except ValueError as exc:
            flash(str(exc), "danger")
    return render_template("registro.html")


@auth_bp.post("/logout")
def logout():
    theme = session.get("theme", "light")
    session.clear()
    session["theme"] = theme
    flash("Sesión cerrada correctamente.", "success")
    return redirect(url_for("auth.login"))
