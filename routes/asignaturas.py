from __future__ import annotations

from flask import Blueprint, abort, render_template

from models.db import get_alumnos_by_asignatura, get_asignatura, get_asignaturas

asignaturas_bp = Blueprint("asignaturas", __name__, url_prefix="/asignaturas")


@asignaturas_bp.route("")
def list_():
    return render_template("asignaturas.html", asignaturas=get_asignaturas())


@asignaturas_bp.route("/<int:asignatura_id>")
def detail(asignatura_id: int):
    asignatura = get_asignatura(asignatura_id)
    if not asignatura:
        abort(404)
    return render_template(
        "asignatura_detail.html",
        asignatura=asignatura,
        alumnos=get_alumnos_by_asignatura(asignatura_id),
    )
