from __future__ import annotations

from flask import Blueprint, abort, render_template

from models.db import get_asignaturas_by_profesor, get_profesor, get_profesor_aggregate, get_profesores

profesores_bp = Blueprint("profesores", __name__, url_prefix="/profesores")


@profesores_bp.route("")
def list_():
    return render_template("profesores.html", profesores=get_profesores())


@profesores_bp.route("/<int:profesor_id>")
def detail(profesor_id: int):
    profesor = get_profesor(profesor_id)
    if not profesor:
        abort(404)
    return render_template(
        "profesor_detail.html",
        profesor=profesor,
        aggregate=get_profesor_aggregate(profesor_id),
        asignaturas=get_asignaturas_by_profesor(profesor_id),
    )
