from __future__ import annotations

from flask import Blueprint, abort, render_template

from models.db import get_alumno, get_alumno_aggregate, get_alumnos, get_asignaturas_by_alumno

alumnos_bp = Blueprint("alumnos", __name__, url_prefix="/alumnos")


@alumnos_bp.route("")
def list_():
    return render_template("alumnos.html", alumnos=get_alumnos())


@alumnos_bp.route("/<int:alumno_id>")
def detail(alumno_id: int):
    alumno = get_alumno(alumno_id)
    if not alumno:
        abort(404)
    return render_template(
        "alumno_detail.html",
        alumno=alumno,
        aggregate=get_alumno_aggregate(alumno_id),
        asignaturas=get_asignaturas_by_alumno(alumno_id),
    )
