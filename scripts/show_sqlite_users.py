from __future__ import annotations

import sqlite3

from config import get_sqlite_db_path


def main() -> None:
    path = get_sqlite_db_path()
    print(f"SQLite DB: {path}")
    with sqlite3.connect(path) as conn:
        rows = conn.execute(
            "SELECT username, role, LENGTH(password_hash) AS hash_length FROM users ORDER BY id;"
        ).fetchall()
    for username, role, hash_length in rows:
        print(f"{username} | {role} | hash_length={hash_length}")


if __name__ == "__main__":
    main()
