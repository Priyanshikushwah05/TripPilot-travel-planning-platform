"""
Step 13 concept: external APIs + Step 15 concept: async FastAPI.
Note these route functions are `async def` - because httpx.AsyncClient calls
inside weather_service are awaited, FastAPI can serve other requests while
waiting on the weather API's response instead of blocking a whole thread.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.core.deps import get_owned_trip
from app.models.trip import Trip
from app.services import weather_service

router = APIRouter(prefix="/trips/{trip_id}/weather", tags=["weather"])


@router.get("")
async def get_trip_weather(trip: Trip = Depends(get_owned_trip)):
    location = await weather_service.geocode_destination(trip.destination)
    if not location:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Could not locate destination")

    forecast = await weather_service.get_forecast(location["latitude"], location["longitude"])
    for day in forecast:
        day["condition"] = weather_service.summarize_condition(day["condition_code"])

    return {"location": location, "forecast": forecast}


@router.post("/apply")
async def apply_weather_to_itinerary(
    trip: Trip = Depends(get_owned_trip),
    db: Session = Depends(get_db),
):
    """Fills in weather_summary on each ItineraryDay so the frontend can show
    'rainy - consider an indoor alternative' next to that day's plan."""
    location = await weather_service.geocode_destination(trip.destination)
    if not location:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Could not locate destination")

    forecast = await weather_service.get_forecast(location["latitude"], location["longitude"], days=16)
    forecast_by_date = {f["date"]: f for f in forecast}

    updated = 0
    for day in trip.days:
        if day.date and str(day.date) in forecast_by_date:
            f = forecast_by_date[str(day.date)]
            condition = weather_service.summarize_condition(f["condition_code"])
            day.weather_summary = f"{condition}, {f['temp_min']}-{f['temp_max']}°C"
            updated += 1

    db.commit()
    return {"days_updated": updated}
