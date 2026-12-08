import sqlite3
from pathlib import Path

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "team.db"

SEED_MEMBERS = [
    ("Aarav Sharma", "Frontend Developer", True),
    ("Priya Nair", "Backend Engineer", True),
    ("Rohan Mehta", "UI/UX Designer", False),
    ("Ananya Iyer", "Product Manager", True),
    ("Vikram Patel", "QA Engineer", False),
    ("Sneha Kulkarni", "DevOps Engineer", True),
    ("Karthik Reddy", "Full Stack Developer", False),
]


def get_connection(db_path: Path | str = DEFAULT_DB_PATH) -> sqlite3.Connection:
    """Open a SQLite connection configured to return rows as dictionaries."""
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def _row_to_member(row: sqlite3.Row) -> dict:
    """Convert a SQLite member row into a JSON-serializable dictionary."""
    return {
        "id": row["id"],
        "name": row["name"],
        "role": row["role"],
        "available": bool(row["available"]),
    }


def init_db(db_path: Path | str = DEFAULT_DB_PATH) -> None:
    """Create the members table if missing and seed initial members once."""
    with get_connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS members (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                role TEXT NOT NULL,
                available BOOLEAN NOT NULL DEFAULT 0 CHECK (available IN (0, 1))
            )
            """
        )
        count = conn.execute("SELECT COUNT(*) FROM members").fetchone()[0]
        if count == 0:
            conn.executemany(
                "INSERT INTO members (name, role, available) VALUES (?, ?, ?)",
                [(name, role, int(available)) for name, role, available in SEED_MEMBERS],
            )
        conn.commit()


def get_all_members(db_path: Path | str = DEFAULT_DB_PATH) -> list[dict]:
    """Return all team members ordered by id."""
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT id, name, role, available FROM members ORDER BY id ASC"
        ).fetchall()
    return [_row_to_member(row) for row in rows]


def update_member_availability(
    member_id: int, available: bool, db_path: Path | str = DEFAULT_DB_PATH
) -> dict | None:
    """Update a member's availability and return the updated record, or None if missing."""
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            "UPDATE members SET available = ? WHERE id = ?",
            (int(available), member_id),
        )
        conn.commit()
        if cursor.rowcount == 0:
            return None
        row = conn.execute(
            "SELECT id, name, role, available FROM members WHERE id = ?",
            (member_id,),
        ).fetchone()
    return _row_to_member(row) if row is not None else None
