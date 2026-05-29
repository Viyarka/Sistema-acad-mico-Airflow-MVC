from routes.alumnos import alumnos_bp
from routes.asignaturas import asignaturas_bp
from routes.auth import auth_bp
from routes.main import main_bp
from routes.matriculas import matriculas_bp
from routes.profesores import profesores_bp

__all__ = [
    "alumnos_bp",
    "asignaturas_bp",
    "auth_bp",
    "main_bp",
    "matriculas_bp",
    "profesores_bp",
]
