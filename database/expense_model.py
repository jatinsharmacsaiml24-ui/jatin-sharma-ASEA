import sqlite3
from typing import List, Dict, Any
from .connection import get_connection

# ---------------------------------------------------------------------------
# Low‑level data‑access functions for the `expenses` table.
# All functions return plain Python structures (dicts, numbers) – no ORM.
# ---------------------------------------------------------------------------

def _row_to_dict(row: sqlite3.Row) -> Dict[str, Any]:
    """Convert a sqlite3.Row to a plain dict."""
    return dict(row)


def create_expense(data: Dict[str, Any]) -> Dict[str, Any]:
    """Insert a new expense/income record and return the created row.

    Expected keys in `data`: title, amount, category, type, date.
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO expenses (title, amount, category, type, date)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                data["title"],
                data["amount"],
                data["category"],
                data["type"],
                data["date"],
            ),
        )
        conn.commit()
        new_id = cur.lastrowid
        cur.execute("SELECT * FROM expenses WHERE id = ?", (new_id,))
        row = cur.fetchone()
        return _row_to_dict(row)
    finally:
        conn.close()


def get_all_expenses() -> List[Dict[str, Any]]:
    """Return every row from the `expenses` table ordered by date descending."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM expenses ORDER BY date DESC")
        rows = cur.fetchall()
        return [_row_to_dict(r) for r in rows]
    finally:
        conn.close()


def delete_expense(expense_id: int) -> bool:
    """Delete a row by id. Returns True if a row was removed."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def get_summary() -> Dict[str, float]:
    """Calculate total income, total expenses and balance.

    Returns a dict: {"income": float, "expenses": float, "balance": float}
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT
                SUM(CASE WHEN type = 'Income' THEN amount ELSE 0 END) AS income,
                SUM(CASE WHEN type = 'Expense' THEN amount ELSE 0 END) AS expenses
            FROM expenses;
            """
        )
        row = cur.fetchone()
        income = row["income"] if row["income"] is not None else 0.0
        expenses = row["expenses"] if row["expenses"] is not None else 0.0
        return {"income": float(income), "expenses": float(expenses), "balance": float(income - expenses)}
    finally:
        conn.close()

__all__ = [
    "create_expense",
    "get_all_expenses",
    "delete_expense",
    "get_summary",
]
