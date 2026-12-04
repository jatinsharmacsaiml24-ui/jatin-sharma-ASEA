from fastapi import APIRouter, HTTPException
from typing import List

from backend.schemas import ExpenseCreate, ExpenseRead, SummaryRead
from backend.services import (
    add_transaction,
    get_all_transactions,
    delete_transaction,
    get_summary,
)

router = APIRouter(prefix="/api", tags=["transactions"])

@router.get("/health", response_model=dict)
async def health_check():
    """Return health status for the `/api/health` endpoint."""
    return {"status": "healthy"}

# NOTE: The non‑prefixed health endpoint must be registered on the FastAPI
# application itself, not on the router that carries the `/api` prefix.  It is
# therefore removed from this file.

@router.post("/transactions", response_model=ExpenseRead, status_code=201)
async def create_transaction(transaction: ExpenseCreate):
    """Create a new transaction."""
    try:
        return add_transaction(transaction)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@router.get("/transactions", response_model=List[ExpenseRead])
async def read_transactions():
    """Get all transactions."""
    return get_all_transactions()

@router.delete("/transactions/{transaction_id}", status_code=204)
async def remove_transaction(transaction_id: int):
    """Delete a transaction by ID."""
    success = delete_transaction(transaction_id)
    if not success:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return None

@router.get("/summary", response_model=SummaryRead)
async def summary():
    """Get summary of income, expenses and balance."""
    return get_summary()
