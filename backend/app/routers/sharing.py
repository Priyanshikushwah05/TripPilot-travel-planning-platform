"""
Public share link: NOT behind get_current_user, on purpose - anyone with the
link (which contains an unguessable UUID, not the numeric trip id) can view
a read-only itinerary. This is a deliberate, narrow exception to "everything
requires auth", same pattern real products (Google Docs share links, etc.) use.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.database import get_db
from app.core.deps import get_owned_trip
from app.models.trip import Trip
from app.schemas.trip import TripOut, ItineraryDayOut
from app.services.pdf_service import build_itinerary_pdf

router = APIRouter(tags=["sharing"])


@router.get("/share/{share_token}")
def view_shared_trip(share_token: str, db: Session = Depends(get_db)):
    trip = db.query(Trip).filter(Trip.share_token == share_token).first()
    if not trip:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Shared trip not found")
    return {
        "trip": TripOut.model_validate(trip),
        "days": [ItineraryDayOut.model_validate(d) for d in trip.days],
    }


@router.get("/trips/{trip_id}/export.pdf")
def export_itinerary_pdf(trip: Trip = Depends(get_owned_trip)):
    pdf_bytes = build_itinerary_pdf(trip)
    filename = f"trippilot-{trip.destination.replace(' ', '_')}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
