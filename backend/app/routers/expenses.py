from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.core.deps import get_owned_trip
from app.models.trip import Trip
from app.models.expense import Expense
from app.schemas.expense import ExpenseCreate, ExpenseOut, BudgetSummary

router = APIRouter(prefix="/trips/{trip_id}/expenses", tags=["expenses"])


@router.post("", response_model=ExpenseOut, status_code=status.HTTP_201_CREATED)
def add_expense(payload: ExpenseCreate, trip: Trip = Depends(get_owned_trip), db: Session = Depends(get_db)):
    expense = Expense(trip_id=trip.id, **payload.model_dump())
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense


@router.get("", response_model=list[ExpenseOut])
def list_expenses(trip: Trip = Depends(get_owned_trip)):
    return trip.expenses


@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_expense(expense_id: int, trip: Trip = Depends(get_owned_trip), db: Session = Depends(get_db)):
    expense = next((e for e in trip.expenses if e.id == expense_id), None)
    if not expense:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found")
    db.delete(expense)
    db.commit()
    return None


@router.get("/summary", response_model=BudgetSummary)
def expense_summary(trip: Trip = Depends(get_owned_trip)):
    by_category: dict[str, float] = {}
    for e in trip.expenses:
        by_category[e.category] = by_category.get(e.category, 0) + e.amount

    total_spent = sum(by_category.values())

    planned: dict[str, float] = {}
    for day in trip.days:
        for item in day.items:
            key = item.category or "misc"
            planned[key] = planned.get(key, 0) + (item.estimated_cost or 0)

    return BudgetSummary(
        total_budget=trip.budget,
        total_spent=total_spent,
        remaining=trip.budget - total_spent,
        by_category_spent=by_category,
        by_category_planned=planned,
    )
