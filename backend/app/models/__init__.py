"""
Importing every model here means a single `from app import models` (done in
main.py before create_all()) registers all tables with Base.metadata.
Without this, SQLAlchemy wouldn't know a model exists and wouldn't create its table.
"""
from app.models.user import User
from app.models.trip import Trip, ItineraryDay, ItineraryItem
from app.models.expense import Expense
from app.models.favorite import Favorite
