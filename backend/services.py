import sqlite3
from typing import List, Dict, Any
from datetime import date

from database.connection import get_connection
from backend.schemas import ExpenseCreate, ExpenseRead, SummaryRead

def _row_to_dict(row: sqlite3.Row) -> Dict[str, Any]:
    return dict(row)

def create_tables() -> None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            amount REAL NOT NULL CHECK (amount >= 0),
            category TEXT NOT NULL,
            type TEXT NOT NULL CHECK (type IN ('Income', 'Expense')),
            date DATE NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()

# Initialize tables at import time
create_tables()

def add_transaction(data: ExpenseCreate) -> ExpenseRead:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO expenses (title, amount, category, type, date)
        VALUES (?, ?, ?, ?, ?)
        """,
        (data.title, data.amount, data.category, data.type, data.date)
    )
    conn.commit()
    row_id = cur.lastrowid
    cur.execute("SELECT * FROM expenses WHERE id = ?", (row_id,))
    row = cur.fetchone()
    conn.close()
    return ExpenseRead(**_row_to_dict(row))

def get_all_transactions() -> List[ExpenseRead]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM expenses ORDER BY date DESC")
    rows = cur.fetchall()
    conn.close()
    return [ExpenseRead(**_row_to_dict(r)) for r in rows]

def delete_transaction(transaction_id: int) -> bool:
    """Delete a transaction and return ``True`` if a row was removed.

    The previous implementation always returned ``None`` which the route
    interpreted as a failure, causing a 404 response even when the deletion
    succeeded. Returning a boolean allows the route to correctly distinguish
    between "not found" and successful deletion.
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM expenses WHERE id = ?", (transaction_id,))
    conn.commit()
    rows_deleted = cur.rowcount
    conn.close()
    return rows_deleted > 0

def get_summary() -> SummaryRead:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT
            SUM(CASE WHEN type = 'Income' THEN amount ELSE 0 END) AS total_income,
            SUM(CASE WHEN type = 'Expense' THEN amount ELSE 0 END) AS total_expense
        FROM expenses
        """
    )
    row = cur.fetchone()
    conn.close()
    total_income = row["total_income"] or 0.0
    total_expense = row["total_expense"] or 0.0
    balance = total_income - total_expense
    return SummaryRead(total_income=total_income, total_expense=total_expense, balance=balance)
