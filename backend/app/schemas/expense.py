from datetime import date as date_type
from pydantic import BaseModel, Field


class ExpenseCreate(BaseModel):
    category: str = Field(min_length=1, max_length=50)
    amount: float = Field(gt=0)
    note: str | None = None
    date: date_type | None = None


class ExpenseOut(BaseModel):
    id: int
    trip_id: int
    category: str
    amount: float
    note: str | None
    date: date_type | None

    class Config:
        from_attributes = True


class BudgetSummary(BaseModel):
    total_budget: float
    total_spent: float
    remaining: float
    by_category_spent: dict[str, float]
    by_category_planned: dict[str, float]
