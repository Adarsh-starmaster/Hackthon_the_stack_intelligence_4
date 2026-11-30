"""Opening and creating the SQLite database.

    python -m database.connection     creates database/data/onboarding.db
"""

import sqlite3
from pathlib import Path

DATABASE_FOLDER = Path(__file__).resolve().parent
SCHEMA_PATH = DATABASE_FOLDER / "schema.sql"
DATA_FOLDER = DATABASE_FOLDER / "data"
DATABASE_PATH = DATA_FOLDER / "onboarding.db"


def get_connection(database_path=DATABASE_PATH):
    """Open a connection with foreign-key checks switched on."""
    Path(database_path).parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(database_path, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_database(database_path=DATABASE_PATH):
    """Create any table that does not exist yet."""
    connection = get_connection(database_path)
    try:
        connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        connection.commit()
    finally:
        connection.close()


if __name__ == "__main__":
    init_database()
    print(f"Database ready at: {DATABASE_PATH}")
