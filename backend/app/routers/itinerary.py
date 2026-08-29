"""
Step 14 concept in action: the route itself stays thin - it just calls
ai_service.generate_itinerary() and saves the result. All the prompt
engineering lives in the service, not here.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.core.deps import get_owned_trip
from app.models.trip import Trip, ItineraryDay, ItineraryItem
from app.schemas.trip import ItineraryDayOut, ItineraryGenerateRequest
from app.schemas.expense import BudgetSummary
from app.services import ai_service

router = APIRouter(prefix="/trips/{trip_id}/itinerary", tags=["itinerary"])


@router.post("/generate", response_model=list[ItineraryDayOut])
def generate_itinerary(
    payload: ItineraryGenerateRequest,
    trip: Trip = Depends(get_owned_trip),
    db: Session = Depends(get_db),
):
    if trip.days and not payload.regenerate:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Itinerary already exists. Pass regenerate=true to overwrite it.",
        )

    try:
        days_data = ai_service.generate_itinerary(
            destination=trip.destination,
            start_date=trip.start_date,
            end_date=trip.end_date,
            travelers=trip.travelers,
            budget=trip.budget,
            travel_style=trip.travel_style,
            interests=trip.interests or [],
            extra_notes=payload.extra_notes,
        )
    except RuntimeError as e:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(e))
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"{e} — check GEMINI_API_KEY in backend/.env and restart the server.",
        )
    except ResourceWarning:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Gemini's free-tier rate limit was hit. Wait a minute and try again.",
        )

    # wipe any existing days if regenerating
    for day in list(trip.days):
        db.delete(day)
    db.flush()

    for day_data in days_data:
        day = ItineraryDay(trip_id=trip.id, day_number=day_data["day_number"], date=day_data["date"])
        db.add(day)
        db.flush()  # get day.id before creating items
        for item_data in day_data["items"]:
            db.add(ItineraryItem(
                day_id=day.id,
                time_of_day=item_data.get("time_of_day"),
                title=item_data["title"],
                description=item_data.get("description"),
                category=item_data.get("category"),
                location=item_data.get("location"),
                estimated_cost=item_data.get("estimated_cost", 0),
            ))

    db.commit()
    db.refresh(trip)
    return trip.days


@router.get("", response_model=list[ItineraryDayOut])
def get_itinerary(trip: Trip = Depends(get_owned_trip)):
    return trip.days


@router.get("/budget", response_model=BudgetSummary)
def get_planned_budget(trip: Trip = Depends(get_owned_trip)):
    """Budget breakdown based on the *planned* itinerary items (not actual expenses)."""
    by_category: dict[str, float] = {}
    for day in trip.days:
        for item in day.items:
            key = item.category or "misc"
            by_category[key] = by_category.get(key, 0) + (item.estimated_cost or 0)

    total_planned = sum(by_category.values())
    return BudgetSummary(
        total_budget=trip.budget,
        total_spent=0,
        remaining=trip.budget - total_planned,
        by_category_spent={},
        by_category_planned=by_category,
    )
