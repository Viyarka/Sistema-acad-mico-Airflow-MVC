from __future__ import annotations

from flask import Blueprint, redirect, render_template, request, session, url_for

from models.auth_db import verify_password

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("auth/login.html")

    username = (request.form.get("username") or "").strip()
    password = request.form.get("password") or ""

    if verify_password(username, password):
        session["username"] = username
        return redirect(url_for("main.index"))

    return render_template(
        "auth/login.html",
        error="Usuario o contraseña incorrectos.",
        username=username,
    ), 401


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
