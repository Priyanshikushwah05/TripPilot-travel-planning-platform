"""
Step 9 concept: CRUD. This router is the cleanest example of all four
operations (Create/Read/Update/Delete) against one resource: trips.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.core.deps import get_current_user, get_owned_trip
from app.models.user import User
from app.models.trip import Trip
from app.schemas.trip import TripCreate, TripUpdate, TripOut

router = APIRouter(prefix="/trips", tags=["trips"])


@router.post("", response_model=TripOut, status_code=status.HTTP_201_CREATED)
def create_trip(payload: TripCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    trip = Trip(user_id=user.id, **payload.model_dump())
    db.add(trip)
    db.commit()
    db.refresh(trip)
    return trip


@router.get("", response_model=list[TripOut])
def list_trips(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.query(Trip).filter(Trip.user_id == user.id).order_by(Trip.start_date.desc()).all()


@router.get("/{trip_id}", response_model=TripOut)
def get_trip(trip: Trip = Depends(get_owned_trip)):
    return trip


@router.put("/{trip_id}", response_model=TripOut)
def update_trip(payload: TripUpdate, trip: Trip = Depends(get_owned_trip), db: Session = Depends(get_db)):
    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(trip, field, value)
    db.commit()
    db.refresh(trip)
    return trip


@router.delete("/{trip_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_trip(trip: Trip = Depends(get_owned_trip), db: Session = Depends(get_db)):
    db.delete(trip)
    db.commit()
    return None
