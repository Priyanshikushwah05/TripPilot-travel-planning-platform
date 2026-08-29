"""
Step 14 concept: AI integration.

Everything Gemini-specific lives in this one file. If you ever want to swap
to a different provider, this is the only file you'd touch — every router
just calls generate_itinerary() / answer_travel_question() and gets plain
Python data back.

Uses Google's Gemini API via the newer unified `google-genai` SDK (free tier,
no credit card required) - get a key at https://aistudio.google.com/app/apikey

Note on "thinking": Gemini 3.x models reason internally before answering,
and that reasoning shares the same output-token budget as the actual answer.
We constrain thinking_level to "low" and give a generous max_output_tokens
so multi-day itineraries don't get cut short.
"""
import json
from datetime import date, timedelta

from google import genai
from google.genai import types
from google.genai import errors as genai_errors

from app.config import settings

_client = genai.Client(api_key=settings.GEMINI_API_KEY) if settings.GEMINI_API_KEY else None

MODEL_NAME = "gemini-3.6-flash"


def _require_configured():
    if _client is None:
        raise RuntimeError(
            "GEMINI_API_KEY is not set. Add it to backend/.env to enable AI features. "
            "Get a free key at https://aistudio.google.com/app/apikey"
        )


def _extract_json(raw_text: str) -> dict:
    """Gemini sometimes wraps JSON in ```json fences despite instructions not to - strip them."""
    text = raw_text.strip()
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    return json.loads(text.strip())


def _handle_api_error(e: genai_errors.APIError):
    if e.code in (401, 403):
        raise PermissionError("Gemini API key is missing, invalid, or rejected") from e
    if e.code == 429:
        raise ResourceWarning("Gemini's free-tier rate limit was hit") from e
    raise


def generate_itinerary(
    destination: str,
    start_date: date,
    end_date: date,
    travelers: int,
    budget: float,
    travel_style: str | None,
    interests: list[str],
    extra_notes: str | None = None,
) -> list[dict]:
    """
    Returns a list of day dicts like:
    [
      {
        "day_number": 1,
        "date": "2026-09-01",
        "items": [
          {"time_of_day": "morning", "title": "...", "description": "...",
           "category": "sightseeing", "location": "...", "estimated_cost": 15.0}
        ]
      },
      ...
    ]
    """
    _require_configured()
    num_days = (end_date - start_date).days + 1

    prompt = f"""You are a travel planning assistant. Create a day-by-day itinerary.

Destination: {destination}
Trip length: {num_days} days ({start_date.isoformat()} to {end_date.isoformat()})
Travelers: {travelers}
Total budget (whole trip): {budget}
Travel style: {travel_style or "not specified"}
Interests: {", ".join(interests) if interests else "not specified"}
Extra notes: {extra_notes or "none"}

You MUST return exactly {num_days} day objects, with day_number running from 1 to {num_days}
inclusive - do not stop after day 1, and do not skip any day in between.

Return ONLY valid JSON (no markdown fences, no commentary) matching exactly this shape
(shown here with only 1 example day for brevity - your real output must contain all
{num_days} days):
{{
  "days": [
    {{
      "day_number": 1,
      "items": [
        {{
          "time_of_day": "morning",
          "title": "short activity title",
          "description": "1-2 sentence description",
          "category": "sightseeing|food|activity|transport|relaxation",
          "location": "specific place name",
          "estimated_cost": 0
        }}
      ]
    }}
  ]
}}

Include 3-5 items per day (morning/afternoon/evening) for EVERY one of the {num_days} days.
Keep estimated_cost realistic in local-experience terms per person, as a plain number.
Make sure the sum across all days stays roughly within the given budget.
Remember: the "days" array must contain {num_days} entries total, not just one."""

    try:
        response = _client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                max_output_tokens=8192,
                thinking_config=types.ThinkingConfig(thinking_budget=1024),
            ),
        )
    except genai_errors.APIError as e:
        _handle_api_error(e)

    if not response.text:
        raise ValueError(
            "Gemini returned an empty response (it may have used its whole token budget "
            "on internal reasoning). Try regenerating, or try a shorter trip."
        )

    data = _extract_json(response.text)

    returned_days = {d["day_number"] for d in data["days"]}
    expected_days = set(range(1, num_days + 1))
    if returned_days != expected_days:
        missing = sorted(expected_days - returned_days)
        raise ValueError(
            f"Gemini returned {len(returned_days)}/{num_days} days (missing: {missing}). "
            "Try regenerating - this can happen occasionally with longer trips."
        )

    days = []
    for day in data["days"]:
        day_date = start_date + timedelta(days=day["day_number"] - 1)
        days.append({
            "day_number": day["day_number"],
            "date": day_date,
            "items": day["items"],
        })
    return days


def answer_travel_question(question: str, trip_context: dict) -> str:
    """
    trip_context is a plain dict summarizing the trip (destination, dates,
    remaining budget, today's/upcoming itinerary) so the assistant can give
    grounded answers like "I have ₹2,000 left, what can I do tomorrow?"
    """
    _require_configured()

    prompt = f"""You are TripPilot's travel assistant, helping a traveler with their
existing trip. Use ONLY the trip context below to answer; be specific and practical.

Trip context (JSON):
{json.dumps(trip_context, default=str)}

Traveler's question: {question}

Answer conversationally in 2-4 sentences. If the question involves money, do the
arithmetic explicitly using the remaining budget given above."""

    try:
        response = _client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                max_output_tokens=1024,
                thinking_config=types.ThinkingConfig(thinking_budget=1024),
            ),
        )
    except genai_errors.APIError as e:
        _handle_api_error(e)

    return response.text or "Sorry, I couldn't come up with an answer that time - try asking again."
