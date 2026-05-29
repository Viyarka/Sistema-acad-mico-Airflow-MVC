from __future__ import annotations

import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    print("Executing academic PostgreSQL DAG locally...")
    runpy.run_path(str(ROOT / "dags" / "dag_academico_postgres.py"), run_name="__main__")
    print("\nExecuting SQLite users DAG locally...")
    runpy.run_path(str(ROOT / "dags" / "dag_usuarios_sqlite.py"), run_name="__main__")
    print("\nBoth DAG files executed successfully in local mode.")


if __name__ == "__main__":
    main()
