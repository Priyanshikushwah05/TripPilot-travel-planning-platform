from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.core.deps import get_current_admin
from app.models.user import User
from app.models.trip import Trip
from app.models.expense import Expense
from app.schemas.user import UserOut
from app.schemas.trip import TripOut

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(get_current_admin)])


@router.get("/stats")
def system_stats(db: Session = Depends(get_db)):
    return {
        "total_users": db.query(func.count(User.id)).scalar(),
        "total_trips": db.query(func.count(Trip.id)).scalar(),
        "total_expenses_logged": db.query(func.count(Expense.id)).scalar(),
        "total_expense_amount": db.query(func.coalesce(func.sum(Expense.amount), 0)).scalar(),
    }


@router.get("/users", response_model=list[UserOut])
def list_all_users(db: Session = Depends(get_db)):
    return db.query(User).order_by(User.created_at.desc()).all()


@router.get("/trips", response_model=list[TripOut])
def list_all_trips(db: Session = Depends(get_db)):
    return db.query(Trip).order_by(Trip.created_at.desc()).all()

# NOTE on "API activity" from the spec: tracking real request logs needs
# middleware (e.g. logging each request to a table, or hooking up something
# like Prometheus). That's a Step-19-and-beyond topic once the core CRUD is
# solid - flagged here rather than faked with placeholder numbers.
