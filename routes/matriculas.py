from __future__ import annotations

from flask import Blueprint, abort, redirect, render_template, request, url_for

from models.db import create_matricula, get_matricula, get_matriculas

matriculas_bp = Blueprint("matriculas", __name__, url_prefix="/matriculas")


@matriculas_bp.route("")
def list_():
    return render_template("matriculas.html", matriculas=get_matriculas())


@matriculas_bp.route("/<int:alumno_id>/<int:asignatura_id>")
def detail(alumno_id: int, asignatura_id: int):
    matricula = get_matricula(alumno_id, asignatura_id)
    if not matricula:
        abort(404)
    return render_template("matricula_detail.html", matricula=matricula)


@matriculas_bp.route("/new", methods=["POST"])
def new():
    alumno_id = int(request.form["alumno_id"])
    asignatura_id = int(request.form["asignatura_id"])
    create_matricula(alumno_id, asignatura_id)
    return redirect(url_for("matriculas.list_"))
