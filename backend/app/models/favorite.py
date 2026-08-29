from sqlalchemy import Column, Integer, String, ForeignKey, JSON, DateTime, func
from sqlalchemy.orm import relationship

from app.database import Base


class Favorite(Base):
    __tablename__ = "favorites"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    trip_id = Column(Integer, ForeignKey("trips.id"), nullable=True)  # optional link to a trip

    place_type = Column(String(30), nullable=False)   # "attraction" / "restaurant" / "activity"
    place_name = Column(String(200), nullable=False)
    place_data = Column(JSON, default=dict)            # raw data from Places API (address, rating, etc.)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="favorites")
