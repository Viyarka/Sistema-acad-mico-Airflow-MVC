from __future__ import annotations

import psycopg

from config import load_config
from models.entities import Alumno, Asignatura, Matricula, Profesor


def get_connection():
    cfg = load_config()
    return psycopg.connect(**cfg)


def get_table_counts() -> list[tuple[str, int]]:
    with get_connection() as conn, conn.cursor() as cur:
        rows: list[tuple[str, int]] = []
        for table in ["profesores", "alumnos", "asignaturas", "matriculas"]:
            cur.execute(f"SELECT COUNT(*) FROM {table};")
            rows.append((table, cur.fetchone()[0]))
        return rows


def get_profesores() -> list[dict]:
    sql = """
        SELECT p.profesor_id, p.nombre, COUNT(a.asignatura_id) AS n_asignaturas
        FROM profesores p
        LEFT JOIN asignaturas a ON a.profesor_id = p.profesor_id
        GROUP BY p.profesor_id, p.nombre
        ORDER BY p.profesor_id;
    """
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(sql)
        return [
            {"profesor_id": r[0], "nombre": r[1], "n_asignaturas": r[2]}
            for r in cur.fetchall()
        ]


def get_profesor(profesor_id: int) -> Profesor | None:
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT profesor_id, nombre FROM profesores WHERE profesor_id = %s;",
            (profesor_id,),
        )
        row = cur.fetchone()
    return Profesor(*row) if row else None


def get_asignaturas_by_profesor(profesor_id: int) -> list[dict]:
    sql = """
        SELECT a.asignatura_id, a.nombre, COUNT(m.alumno_id) AS n_alumnos
        FROM asignaturas a
        LEFT JOIN matriculas m ON m.asignatura_id = a.asignatura_id
        WHERE a.profesor_id = %s
        GROUP BY a.asignatura_id, a.nombre
        ORDER BY a.asignatura_id;
    """
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(sql, (profesor_id,))
        return [
            {"asignatura_id": r[0], "nombre": r[1], "n_alumnos": r[2]}
            for r in cur.fetchall()
        ]


def get_profesor_aggregate(profesor_id: int) -> dict:
    sql = """
        SELECT
            p.profesor_id,
            COUNT(DISTINCT a.asignatura_id) AS n_asignaturas,
            COUNT(DISTINCT m.alumno_id) AS n_alumnos_distintos
        FROM profesores p
        LEFT JOIN asignaturas a ON a.profesor_id = p.profesor_id
        LEFT JOIN matriculas m ON m.asignatura_id = a.asignatura_id
        WHERE p.profesor_id = %s
        GROUP BY p.profesor_id;
    """
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(sql, (profesor_id,))
        row = cur.fetchone()
    return {
        "profesor_id": row[0],
        "n_asignaturas": row[1],
        "n_alumnos_distintos": row[2],
    } if row else {"profesor_id": profesor_id, "n_asignaturas": 0, "n_alumnos_distintos": 0}


def get_alumnos() -> list[dict]:
    sql = """
        SELECT al.alumno_id, al.nombre, al.email, COUNT(m.asignatura_id) AS n_matriculas
        FROM alumnos al
        LEFT JOIN matriculas m ON m.alumno_id = al.alumno_id
        GROUP BY al.alumno_id, al.nombre, al.email
        ORDER BY al.alumno_id;
    """
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(sql)
        return [
            {"alumno_id": r[0], "nombre": r[1], "email": r[2], "n_matriculas": r[3]}
            for r in cur.fetchall()
        ]


def get_alumno(alumno_id: int) -> Alumno | None:
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT alumno_id, nombre, email FROM alumnos WHERE alumno_id = %s;",
            (alumno_id,),
        )
        row = cur.fetchone()
    return Alumno(*row) if row else None


def get_asignaturas_by_alumno(alumno_id: int) -> list[dict]:
    sql = """
        SELECT a.asignatura_id, a.nombre, p.profesor_id, p.nombre, m.created_at
        FROM matriculas m
        JOIN asignaturas a ON a.asignatura_id = m.asignatura_id
        JOIN profesores p ON p.profesor_id = a.profesor_id
        WHERE m.alumno_id = %s
        ORDER BY a.asignatura_id;
    """
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(sql, (alumno_id,))
        return [
            {
                "asignatura_id": r[0],
                "asignatura_nombre": r[1],
                "profesor_id": r[2],
                "profesor_nombre": r[3],
                "created_at": r[4],
            }
            for r in cur.fetchall()
        ]


def get_alumno_aggregate(alumno_id: int) -> dict:
    sql = """
        SELECT
            al.alumno_id,
            COUNT(DISTINCT m.asignatura_id) AS n_asignaturas,
            COUNT(DISTINCT a.profesor_id) AS n_profesores_distintos
        FROM alumnos al
        LEFT JOIN matriculas m ON m.alumno_id = al.alumno_id
        LEFT JOIN asignaturas a ON a.asignatura_id = m.asignatura_id
        WHERE al.alumno_id = %s
        GROUP BY al.alumno_id;
    """
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(sql, (alumno_id,))
        row = cur.fetchone()
    return {
        "alumno_id": row[0],
        "n_asignaturas": row[1],
        "n_profesores_distintos": row[2],
    } if row else {"alumno_id": alumno_id, "n_asignaturas": 0, "n_profesores_distintos": 0}


def get_asignaturas() -> list[dict]:
    sql = """
        SELECT a.asignatura_id, a.nombre, p.profesor_id, p.nombre, COUNT(m.alumno_id) AS n_alumnos
        FROM asignaturas a
        JOIN profesores p ON p.profesor_id = a.profesor_id
        LEFT JOIN matriculas m ON m.asignatura_id = a.asignatura_id
        GROUP BY a.asignatura_id, a.nombre, p.profesor_id, p.nombre
        ORDER BY a.asignatura_id;
    """
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(sql)
        return [
            {
                "asignatura_id": r[0],
                "nombre": r[1],
                "profesor_id": r[2],
                "profesor_nombre": r[3],
                "n_alumnos": r[4],
            }
            for r in cur.fetchall()
        ]


def get_asignatura(asignatura_id: int) -> dict | None:
    sql = """
        SELECT a.asignatura_id, a.nombre, p.profesor_id, p.nombre
        FROM asignaturas a
        JOIN profesores p ON p.profesor_id = a.profesor_id
        WHERE a.asignatura_id = %s;
    """
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(sql, (asignatura_id,))
        row = cur.fetchone()
    if not row:
        return None
    return {
        "asignatura_id": row[0],
        "nombre": row[1],
        "profesor_id": row[2],
        "profesor_nombre": row[3],
    }


def get_alumnos_by_asignatura(asignatura_id: int) -> list[dict]:
    sql = """
        SELECT al.alumno_id, al.nombre, al.email, m.created_at
        FROM matriculas m
        JOIN alumnos al ON al.alumno_id = m.alumno_id
        WHERE m.asignatura_id = %s
        ORDER BY al.alumno_id;
    """
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(sql, (asignatura_id,))
        return [
            {"alumno_id": r[0], "nombre": r[1], "email": r[2], "created_at": r[3]}
            for r in cur.fetchall()
        ]


def get_matriculas(limit: int = 250) -> list[Matricula]:
    sql = """
        SELECT m.alumno_id, al.nombre, m.asignatura_id, a.nombre, p.nombre, m.created_at
        FROM matriculas m
        JOIN alumnos al ON al.alumno_id = m.alumno_id
        JOIN asignaturas a ON a.asignatura_id = m.asignatura_id
        JOIN profesores p ON p.profesor_id = a.profesor_id
        ORDER BY m.created_at DESC, m.alumno_id, m.asignatura_id
        LIMIT %s;
    """
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(sql, (limit,))
        return [Matricula(*row) for row in cur.fetchall()]


def get_matricula(alumno_id: int, asignatura_id: int) -> Matricula | None:
    sql = """
        SELECT m.alumno_id, al.nombre, m.asignatura_id, a.nombre, p.nombre, m.created_at
        FROM matriculas m
        JOIN alumnos al ON al.alumno_id = m.alumno_id
        JOIN asignaturas a ON a.asignatura_id = m.asignatura_id
        JOIN profesores p ON p.profesor_id = a.profesor_id
        WHERE m.alumno_id = %s AND m.asignatura_id = %s;
    """
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(sql, (alumno_id, asignatura_id))
        row = cur.fetchone()
    return Matricula(*row) if row else None


def create_matricula(alumno_id: int, asignatura_id: int) -> None:
    """Create an enrolment using a transaction. Foreign keys protect integrity."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO matriculas(alumno_id, asignatura_id) VALUES (%s, %s) ON CONFLICT DO NOTHING;",
                (alumno_id, asignatura_id),
            )

