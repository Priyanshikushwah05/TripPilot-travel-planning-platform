"""
Step 6-7 concept: a SQLAlchemy "model" is a Python class that maps to a
database table. Each class attribute (Column) becomes a column in that table.
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, func
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Step 10 concept: relationships. one User -> many Trips/Expenses/Favorites.
    # `cascade="all, delete-orphan"` means deleting a user cleans up their data too.
    trips = relationship("Trip", back_populates="owner", cascade="all, delete-orphan")
    favorites = relationship("Favorite", back_populates="user", cascade="all, delete-orphan")
