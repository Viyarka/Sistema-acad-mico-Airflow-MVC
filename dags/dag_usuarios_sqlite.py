from __future__ import annotations

import os
import sqlite3
from datetime import datetime
from pathlib import Path

from werkzeug.security import generate_password_hash

try:
    from airflow.decorators import dag, task
except ImportError:  # Allows direct execution without Airflow installed.
    dag = None
    task = None

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SQLITE_DB = Path(os.getenv("P4_AUTH_SQLITE_DB", PROJECT_ROOT / "instance" / "auth.db"))

USERS = [
    ("admin", "admin123", "admin"),
    ("profesor", "profesor123", "profesor"),
    ("alumno", "alumno123", "alumno"),
]


def create_sqlite_auth_db() -> str:
    SQLITE_DB.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(SQLITE_DB) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            """
        )
    print(f"SQLite auth database ready: {SQLITE_DB}")
    return str(SQLITE_DB)


def insert_auth_users() -> list[str]:
    SQLITE_DB.parent.mkdir(parents=True, exist_ok=True)
    created: list[str] = []
    with sqlite3.connect(SQLITE_DB) as conn:
        for username, password, role in USERS:
            password_hash = generate_password_hash(password, method="pbkdf2:sha256")
            conn.execute(
                """
                INSERT INTO users(username, password_hash, role)
                VALUES (?, ?, ?)
                ON CONFLICT(username) DO UPDATE SET
                    password_hash = excluded.password_hash,
                    role = excluded.role;
                """,
                (username, password_hash, role),
            )
            created.append(username)
    print("Users inserted/updated in SQLite:")
    for username in created:
        print(f"- {username}")
    print("Passwords are stored as hashes, not plain text.")
    return created


def verify_sqlite_users() -> list[tuple[str, str, int]]:
    with sqlite3.connect(SQLITE_DB) as conn:
        rows = conn.execute(
            "SELECT username, role, LENGTH(password_hash) FROM users ORDER BY id;"
        ).fetchall()
    print("SQLite users:")
    for username, role, hash_len in rows:
        print(f"{username} | {role} | hash_length={hash_len}")
    return rows


if dag and task:
    @dag(
        dag_id="p4_usuarios_sqlite",
        description="Create SQLite auth DB and hashed users for P4 MVC",
        schedule=None,
        start_date=datetime(2026, 1, 1),
        catchup=False,
        tags=["bda", "p4", "sqlite", "auth"],
    )
    def sqlite_users_dag():
        @task
        def t_create_sqlite_db():
            return create_sqlite_auth_db()

        @task
        def t_insert_users():
            return insert_auth_users()

        @task
        def t_verify_users():
            return verify_sqlite_users()

        t_create_sqlite_db() >> t_insert_users() >> t_verify_users()

    sqlite_users_dag()


if __name__ == "__main__":
    create_sqlite_auth_db()
    insert_auth_users()
    verify_sqlite_users()
