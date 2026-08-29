"""
Step 13 concept: calling external APIs from FastAPI.

This uses Open-Meteo (https://open-meteo.com) because it's free and needs NO
API key, which is one less thing to configure while you're learning. It first
geocodes the destination name to lat/lon, then fetches a forecast.

If you'd rather use OpenWeatherMap/WeatherAPI with settings.WEATHER_API_KEY,
just swap the two functions below - routers/weather.py doesn't need to change.
"""
import httpx

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


async def geocode_destination(destination: str) -> dict | None:
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(GEOCODE_URL, params={"name": destination, "count": 1})
        resp.raise_for_status()
        results = resp.json().get("results")
        if not results:
            return None
        top = results[0]
        return {"latitude": top["latitude"], "longitude": top["longitude"], "name": top["name"], "country": top.get("country")}


async def get_forecast(latitude: float, longitude: float, days: int = 7) -> list[dict]:
    """Returns a list like [{"date": "2026-09-01", "temp_max": 30, "temp_min": 21, "condition_code": 3}, ...]"""
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(FORECAST_URL, params={
            "latitude": latitude,
            "longitude": longitude,
            "daily": "temperature_2m_max,temperature_2m_min,weathercode",
            "forecast_days": min(days, 16),
            "timezone": "auto",
        })
        resp.raise_for_status()
        daily = resp.json()["daily"]

    return [
        {
            "date": daily["time"][i],
            "temp_max": daily["temperature_2m_max"][i],
            "temp_min": daily["temperature_2m_min"][i],
            "condition_code": daily["weathercode"][i],
        }
        for i in range(len(daily["time"]))
    ]


def summarize_condition(condition_code: int) -> str:
    """Very rough WMO weather-code -> label mapping for display + itinerary adaptation."""
    if condition_code == 0:
        return "clear"
    if condition_code in (1, 2, 3):
        return "partly cloudy"
    if condition_code in (45, 48):
        return "foggy"
    if condition_code in range(51, 68):
        return "rainy"
    if condition_code in range(71, 87):
        return "snowy"
    if condition_code in range(95, 100):
        return "stormy"
    return "mixed"
