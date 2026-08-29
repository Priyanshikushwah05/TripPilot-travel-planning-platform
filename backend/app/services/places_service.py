"""
Places/Maps integration. Uses Google Places API (Text Search) when
PLACES_API_KEY is set. Without a key, returns clearly-marked mock data so the
rest of the app (favorites, itinerary display) is still testable during
early development - this is a common pattern: build the seam first, plug in
the real key later.
"""
import httpx

from app.config import settings

TEXT_SEARCH_URL = "https://maps.googleapis.com/maps/api/place/textsearch/json"


async def search_places(query: str, place_type: str | None = None) -> list[dict]:
    if not settings.PLACES_API_KEY:
        return [
            {
                "name": f"[MOCK] {query.title()} Spot {i+1}",
                "address": "Add PLACES_API_KEY in .env for real results",
                "rating": 4.5,
                "place_type": place_type or "attraction",
                "latitude": None,
                "longitude": None,
            }
            for i in range(3)
        ]

    params = {"query": query, "key": settings.PLACES_API_KEY}
    if place_type:
        params["type"] = place_type

    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(TEXT_SEARCH_URL, params=params)
        resp.raise_for_status()
        results = resp.json().get("results", [])

    return [
        {
            "name": r.get("name"),
            "address": r.get("formatted_address"),
            "rating": r.get("rating"),
            "place_type": place_type or "attraction",
            "latitude": r.get("geometry", {}).get("location", {}).get("lat"),
            "longitude": r.get("geometry", {}).get("location", {}).get("lng"),
        }
        for r in results[:10]
    ]
