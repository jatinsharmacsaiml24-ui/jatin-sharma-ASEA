from pydantic import BaseModel, ConfigDict
from datetime import date

class ExpenseBase(BaseModel):
    title: str
    amount: float
    category: str
    type: str  # "Income" or "Expense"
    date: date
    model_config = ConfigDict(from_attributes=True)

class ExpenseCreate(ExpenseBase):
    pass

class ExpenseRead(ExpenseBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

class SummaryRead(BaseModel):
    total_income: float
    total_expense: float
    balance: float
    model_config = ConfigDict(from_attributes=True)
