from __future__ import annotations

from configparser import ConfigParser
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
SQLITE_DIR = PROJECT_ROOT / "instance"


def get_sqlite_db_path() -> Path:
    """Path to the SQLite auth database."""
    SQLITE_DIR.mkdir(parents=True, exist_ok=True)
    return SQLITE_DIR / "auth.db"


def load_config(filename: str = "database.ini", section: str = "postgresql") -> dict[str, str]:
    """Load PostgreSQL connection parameters from database.ini."""
    parser = ConfigParser()
    path = PROJECT_ROOT / filename if not Path(filename).is_absolute() else Path(filename)
    parser.read(path)
    if not parser.has_section(section):
        raise RuntimeError(f"Section [{section}] not found in {path}")
    return {key: value for key, value in parser.items(section)}
