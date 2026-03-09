from pathlib import Path
import sqlite3


BASE_DIR = Path(__file__).resolve().parents[3]
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "ai_developer.db"
SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
        conn.executescript(schema_sql)
        conn.commit()

    print(f"DB initialized at: {DB_PATH}")


if __name__ == "__main__":
    main()
