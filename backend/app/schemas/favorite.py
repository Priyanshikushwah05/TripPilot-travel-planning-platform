from datetime import datetime
from pydantic import BaseModel


class FavoriteCreate(BaseModel):
    trip_id: int | None = None
    place_type: str          # "attraction" | "restaurant" | "activity"
    place_name: str
    place_data: dict = {}


class FavoriteOut(BaseModel):
    id: int
    trip_id: int | None
    place_type: str
    place_name: str
    place_data: dict
    created_at: datetime

    class Config:
        from_attributes = True
