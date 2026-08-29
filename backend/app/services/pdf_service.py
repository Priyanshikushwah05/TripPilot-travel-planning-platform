"""
Generates a simple itinerary PDF using reportlab. Kept deliberately basic -
this is a backend-learning project, not a design one. Returns raw PDF bytes
so the router can stream them straight back to the client.
"""
import io

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas

from app.models.trip import Trip


def build_itinerary_pdf(trip: Trip) -> bytes:
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    y = height - 2 * cm

    c.setFont("Helvetica-Bold", 18)
    c.drawString(2 * cm, y, f"TripPilot Itinerary: {trip.destination}")
    y -= 1 * cm

    c.setFont("Helvetica", 11)
    c.drawString(2 * cm, y, f"{trip.start_date} to {trip.end_date}  |  {trip.travelers} traveler(s)  |  Budget: {trip.budget}")
    y -= 1.2 * cm

    for day in trip.days:
        if y < 3 * cm:
            c.showPage()
            y = height - 2 * cm

        c.setFont("Helvetica-Bold", 13)
        label = f"Day {day.day_number}" + (f" — {day.date}" if day.date else "")
        c.drawString(2 * cm, y, label)
        y -= 0.7 * cm

        c.setFont("Helvetica", 10)
        for item in day.items:
            if y < 2 * cm:
                c.showPage()
                y = height - 2 * cm
            line = f"[{item.time_of_day or '-'}] {item.title} ({item.category or 'activity'}) — est. {item.estimated_cost}"
            c.drawString(2.4 * cm, y, line)
            y -= 0.5 * cm
            if item.description:
                c.setFont("Helvetica-Oblique", 9)
                c.drawString(2.8 * cm, y, item.description[:110])
                c.setFont("Helvetica", 10)
                y -= 0.5 * cm
        y -= 0.4 * cm

    c.save()
    buffer.seek(0)
    return buffer.read()
