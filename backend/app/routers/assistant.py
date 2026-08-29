from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.core.deps import get_owned_trip
from app.models.trip import Trip
from app.schemas.assistant import AssistantQuestion, AssistantAnswer
from app.services import ai_service

router = APIRouter(prefix="/trips/{trip_id}/assistant", tags=["assistant"])


@router.post("/ask", response_model=AssistantAnswer)
def ask_assistant(payload: AssistantQuestion, trip: Trip = Depends(get_owned_trip), db: Session = Depends(get_db)):
    total_spent = sum(e.amount for e in trip.expenses)

    context = {
        "destination": trip.destination,
        "start_date": trip.start_date,
        "end_date": trip.end_date,
        "travelers": trip.travelers,
        "total_budget": trip.budget,
        "total_spent": total_spent,
        "remaining_budget": trip.budget - total_spent,
        "itinerary": [
            {
                "day_number": day.day_number,
                "date": day.date,
                "weather": day.weather_summary,
                "items": [
                    {"time_of_day": i.time_of_day, "title": i.title, "category": i.category, "estimated_cost": i.estimated_cost}
                    for i in day.items
                ],
            }
            for day in trip.days
        ],
    }

    try:
        answer = ai_service.answer_travel_question(payload.question, context)
    except RuntimeError as e:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(e))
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

    return AssistantAnswer(answer=answer)
