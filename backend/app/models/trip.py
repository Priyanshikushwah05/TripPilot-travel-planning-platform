import uuid

from sqlalchemy import (
    Column, Integer, String, Float, Date, DateTime, ForeignKey, Text, JSON, func
)
from sqlalchemy.orm import relationship

from app.database import Base


class Trip(Base):
    __tablename__ = "trips"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    destination = Column(String(150), nullable=False)
    start_location = Column(String(150), nullable=True)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    travelers = Column(Integer, default=1)
    budget = Column(Float, default=0)
    travel_style = Column(String(50), nullable=True)   # e.g. "backpacker", "luxury", "family"
    interests = Column(JSON, default=list)              # e.g. ["food", "history", "nightlife"]

    # public share link uses this token instead of the numeric id, so trip
    # numbers can't be enumerated by guessing (/share/3, /share/4, ...)
    share_token = Column(String(36), unique=True, default=lambda: str(uuid.uuid4()))

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    owner = relationship("User", back_populates="trips")
    days = relationship("ItineraryDay", back_populates="trip", cascade="all, delete-orphan", order_by="ItineraryDay.day_number")
    expenses = relationship("Expense", back_populates="trip", cascade="all, delete-orphan")


class ItineraryDay(Base):
    __tablename__ = "itinerary_days"

    id = Column(Integer, primary_key=True, index=True)
    trip_id = Column(Integer, ForeignKey("trips.id"), nullable=False)
    day_number = Column(Integer, nullable=False)
    date = Column(Date, nullable=True)
    weather_summary = Column(String(255), nullable=True)  # filled in by weather service

    trip = relationship("Trip", back_populates="days")
    items = relationship("ItineraryItem", back_populates="day", cascade="all, delete-orphan", order_by="ItineraryItem.id")


class ItineraryItem(Base):
    __tablename__ = "itinerary_items"

    id = Column(Integer, primary_key=True, index=True)
    day_id = Column(Integer, ForeignKey("itinerary_days.id"), nullable=False)

    time_of_day = Column(String(20), nullable=True)   # "morning" / "afternoon" / "evening" / "09:00"
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(50), nullable=True)       # "food", "sightseeing", "activity", "transport"
    location = Column(String(200), nullable=True)
    estimated_cost = Column(Float, default=0)

    day = relationship("ItineraryDay", back_populates="items")
