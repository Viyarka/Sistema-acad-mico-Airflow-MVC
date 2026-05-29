from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path

import psycopg
from faker import Faker

try:
    from airflow.decorators import dag, task
except ImportError:  # Allows direct execution in Windows without Airflow installed.
    dag = None
    task = None

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE_INI = Path(os.getenv("P4_DATABASE_INI", PROJECT_ROOT / "database.ini"))


def load_config() -> dict[str, str]:
    from configparser import ConfigParser

    parser = ConfigParser()
    parser.read(DATABASE_INI)
    if not parser.has_section("postgresql"):
        raise RuntimeError(f"Section [postgresql] not found in {DATABASE_INI}")
    return dict(parser.items("postgresql"))


def check_connection() -> str:
    cfg = load_config()
    with psycopg.connect(**cfg) as conn, conn.cursor() as cur:
        cur.execute("SELECT version();")
        version = cur.fetchone()[0]
    print("PostgreSQL connection OK")
    print(version)
    return version


def create_academic_schema() -> None:
    schema_path = PROJECT_ROOT / "sql" / "schema_academico.sql"
    sql = schema_path.read_text(encoding="utf-8")
    cfg = load_config()
    with psycopg.connect(**cfg) as conn, conn.cursor() as cur:
        cur.execute(sql)
    print("Academic schema created: profesores, alumnos, asignaturas, matriculas")


def seed_academic_data() -> dict[str, int]:
    fake = Faker("es_ES")
    Faker.seed(2026)

    cfg = load_config()
    with psycopg.connect(**cfg) as conn:
        with conn.cursor() as cur:
            print("Cleaning previous academic data...")
            cur.execute("TRUNCATE matriculas, asignaturas, alumnos, profesores RESTART IDENTITY CASCADE;")

            print("Inserting profesores...")
            for i in range(1, 11):
                cur.execute("INSERT INTO profesores(nombre) VALUES (%s);", (fake.name(),))

            print("Inserting alumnos...")
            for i in range(1, 101):
                cur.execute(
                    "INSERT INTO alumnos(nombre, email) VALUES (%s, %s);",
                    (fake.name(), f"alumno{i:03d}@ucjc.local"),
                )

            print("Inserting asignaturas...")
            for i in range(1, 21):
                profesor_id = ((i - 1) % 10) + 1
                cur.execute(
                    "INSERT INTO asignaturas(nombre, profesor_id) VALUES (%s, %s);",
                    (f"Asignatura {i:02d} - {fake.job()[:45]}", profesor_id),
                )

            print("Inserting matriculas...")
            pairs: set[tuple[int, int]] = set()
            alumno_id = 1
            asignatura_id = 1
            while len(pairs) < 200:
                pairs.add((alumno_id, asignatura_id))
                alumno_id = (alumno_id % 100) + 1
                asignatura_id = (asignatura_id % 20) + 1
                if (alumno_id, asignatura_id) in pairs:
                    asignatura_id = ((asignatura_id + len(pairs)) % 20) + 1
            cur.executemany(
                "INSERT INTO matriculas(alumno_id, asignatura_id) VALUES (%s, %s);",
                sorted(pairs),
            )

    print("Academic seed completed")
    return verify_academic_counts()


def verify_academic_counts() -> dict[str, int]:
    cfg = load_config()
    counts: dict[str, int] = {}
    with psycopg.connect(**cfg) as conn, conn.cursor() as cur:
        for table in ["profesores", "alumnos", "asignaturas", "matriculas"]:
            cur.execute(f"SELECT COUNT(*) FROM {table};")
            counts[table] = cur.fetchone()[0]
    print("Final PostgreSQL counts:")
    for table, count in counts.items():
        print(f"{table}: {count}")
    return counts


if dag and task:
    @dag(
        dag_id="p4_academico_postgres",
        description="Create and seed academic PostgreSQL schema for P4",
        schedule=None,
        start_date=datetime(2026, 1, 1),
        catchup=False,
        tags=["bda", "p4", "postgres", "academico"],
    )
    def academic_postgres_dag():
        @task
        def t_check_connection():
            return check_connection()

        @task
        def t_create_schema():
            return create_academic_schema()

        @task
        def t_seed_data():
            return seed_academic_data()

        @task
        def t_verify_counts():
            return verify_academic_counts()

        t_check_connection() >> t_create_schema() >> t_seed_data() >> t_verify_counts()

    academic_postgres_dag()


if __name__ == "__main__":
    check_connection()
    create_academic_schema()
    seed_academic_data()
    verify_academic_counts()
