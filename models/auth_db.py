from __future__ import annotations

import sqlite3
from contextlib import contextmanager

from werkzeug.security import check_password_hash, generate_password_hash

from config import get_sqlite_db_path


@contextmanager
def get_sqlite_connection():
    path = get_sqlite_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def hash_password(password: str) -> str:
    return generate_password_hash(password, method="pbkdf2:sha256")


def get_user_by_username(username: str) -> sqlite3.Row | None:
    with get_sqlite_connection() as conn:
        cur = conn.execute(
            "SELECT id, username, password_hash, role FROM users WHERE username = ?;",
            (username.strip(),),
        )
        return cur.fetchone()


def verify_password(username: str, password: str) -> bool:
    row = get_user_by_username(username)
    if not row:
        return False
    return check_password_hash(row["password_hash"], password)
