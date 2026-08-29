"""
Run with:  uvicorn app.main:app --reload   (from inside backend/)
Docs at:   http://127.0.0.1:8000/docs
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app import models  # noqa: F401  (import registers all tables on Base)
from app.config import settings

from app.routers import auth, trips, itinerary, weather, places, expenses, favorites, assistant, sharing, admin

app = FastAPI(
    title="TripPilot API",
    description="AI-powered travel planning platform",
    version="0.1.0",
)

# Step 3 concept extension: CORS lets your plain HTML/CSS frontend (served
# from a different origin/port, e.g. Live Server on :5500) call this API
# on :8000 without the browser blocking the request.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://127.0.0.1:5500", "http://localhost:5500"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dev-only convenience: creates tables if they don't exist yet.
# Once you're comfortable, switch to Alembic migrations (Step 17/18 territory)
# so schema changes are tracked instead of silently auto-created.
Base.metadata.create_all(bind=engine)

app.include_router(auth.router)
app.include_router(trips.router)
app.include_router(itinerary.router)
app.include_router(weather.router)
app.include_router(places.router)
app.include_router(expenses.router)
app.include_router(favorites.router)
app.include_router(assistant.router)
app.include_router(sharing.router)
app.include_router(admin.router)


@app.get("/")
def root():
    return {"status": "ok", "message": "TripPilot API is running. See /docs for the interactive API explorer."}
