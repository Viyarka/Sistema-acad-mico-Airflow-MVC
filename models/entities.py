from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Profesor:
    profesor_id: int
    nombre: str


@dataclass(frozen=True)
class Alumno:
    alumno_id: int
    nombre: str
    email: str


@dataclass(frozen=True)
class Asignatura:
    asignatura_id: int
    nombre: str
    profesor_id: int
    profesor_nombre: str | None = None


@dataclass(frozen=True)
class Matricula:
    alumno_id: int
    alumno_nombre: str
    asignatura_id: int
    asignatura_nombre: str
    profesor_nombre: str
    created_at: datetime
