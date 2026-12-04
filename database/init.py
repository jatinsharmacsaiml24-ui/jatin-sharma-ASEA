import sqlite3
from .connection import get_connection

# ---------------------------------------------------------------------------
# Schema definition – matches the specification in the prompt.
# ---------------------------------------------------------------------------
_CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    amount REAL NOT NULL CHECK (amount >= 0),
    category TEXT NOT NULL,
    type TEXT NOT NULL CHECK (type IN ('Income', 'Expense')),
    date TEXT NOT NULL
);
"""

# Seed data – idempotent insertion (ignore if a row with same title & date exists).
_SEED_DATA = [
    {
        "title": "Salary",
        "amount": 3000,
        "category": "Income",
        "type": "Income",
        "date": "2024-01-01",
    },
    {
        "title": "Groceries",
        "amount": 150,
        "category": "Food",
        "type": "Expense",
        "date": "2024-01-02",
    },
]


def _seed(conn: sqlite3.Connection):
    """Insert seed rows if they do not already exist."""
    cur = conn.cursor()
    for row in _SEED_DATA:
        cur.execute(
            """
            INSERT INTO expenses (title, amount, category, type, date)
            SELECT ?, ?, ?, ?, ?
            WHERE NOT EXISTS (
                SELECT 1 FROM expenses WHERE title = ? AND date = ?
            );
            """,
            (
                row["title"],
                row["amount"],
                row["category"],
                row["type"],
                row["date"],
                row["title"],
                row["date"],
            ),
        )
    conn.commit()


def init_db():
    """Create tables and seed initial data. Idempotent – safe to call on every start."""
    conn = get_connection()
    try:
        conn.executescript(_CREATE_TABLE_SQL)
        _seed(conn)
    finally:
        conn.close()

# Run automatically when the module is imported so the DB is ready for the app.
init_db()

__all__ = ['init_db']