from __future__ import annotations

from models.db import get_connection


def main() -> None:
    with get_connection() as conn, conn.cursor() as cur:
        for table in ["profesores", "alumnos", "asignaturas", "matriculas"]:
            cur.execute(f"SELECT COUNT(*) FROM {table};")
            print(f"{table}: {cur.fetchone()[0]}")


if __name__ == "__main__":
    main()
