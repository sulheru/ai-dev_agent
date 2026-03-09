from pathlib import Path
import sqlite3


BASE_DIR = Path(__file__).resolve().parents[3]
DB_PATH = BASE_DIR / "data" / "ai_developer.db"


def main() -> None:
    if not DB_PATH.exists():
        print(f"Database not found: {DB_PATH}")
        raise SystemExit(1)

    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type='table'
            ORDER BY name
            """
        ).fetchall()

    print("Tables:")
    for (name,) in rows:
        print(f"- {name}")


if __name__ == "__main__":
    main()
