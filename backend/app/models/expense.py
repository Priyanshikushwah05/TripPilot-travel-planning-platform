from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    trip_id = Column(Integer, ForeignKey("trips.id"), nullable=False)

    category = Column(String(50), nullable=False)   # accommodation/transport/food/activities/misc
    amount = Column(Float, nullable=False)
    note = Column(String(255), nullable=True)
    date = Column(Date, nullable=True)

    trip = relationship("Trip", back_populates="expenses")
