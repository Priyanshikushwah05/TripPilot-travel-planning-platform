from datetime import date, datetime
from datetime import date as date_type
from pydantic import BaseModel, Field, field_validator


class TripCreate(BaseModel):
    destination: str = Field(min_length=1, max_length=150)
    start_location: str | None = None
    start_date: date
    end_date: date
    travelers: int = Field(default=1, ge=1, le=50)
    budget: float = Field(default=0, ge=0)
    travel_style: str | None = None   # "backpacker" | "comfort" | "luxury" | "family" ...
    interests: list[str] = Field(default_factory=list)

    @field_validator("end_date")
    @classmethod
    def end_after_start(cls, v, info):
        start = info.data.get("start_date")
        if start and v < start:
            raise ValueError("end_date must be on or after start_date")
        return v


class TripUpdate(BaseModel):
    destination: str | None = None
    start_location: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    travelers: int | None = Field(default=None, ge=1, le=50)
    budget: float | None = Field(default=None, ge=0)
    travel_style: str | None = None
    interests: list[str] | None = None


class TripOut(BaseModel):
    id: int
    destination: str
    start_location: str | None
    start_date: date
    end_date: date
    travelers: int
    budget: float
    travel_style: str | None
    interests: list[str]
    share_token: str
    created_at: datetime

    class Config:
        from_attributes = True


# ---- Itinerary ----

class ItineraryItemOut(BaseModel):
    id: int
    time_of_day: str | None
    title: str
    description: str | None
    category: str | None
    location: str | None
    estimated_cost: float

    class Config:
        from_attributes = True


class ItineraryDayOut(BaseModel):
    id: int
    day_number: int
    date: date_type | None
    weather_summary: str | None
    items: list[ItineraryItemOut] = []

    class Config:
        from_attributes = True


class ItineraryGenerateRequest(BaseModel):
    """Optional overrides when (re)generating an itinerary for a trip."""
    regenerate: bool = False
    extra_notes: str | None = None
